# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML==6.0.3", "markdown-it-py==4.4.0", "mdurl==0.1.2"]
# ///
"""Compile a Wyrd manuscript without modifying its source files."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import NamedTemporaryFile
import unicodedata

try:
    import yaml
except ImportError:
    yaml = None

try:
    from markdown_it import MarkdownIt
except ImportError:
    MarkdownIt = None


class CompileError(Exception):
    """The input cannot be compiled safely."""


FRONTMATTER_START = re.compile(r"\A---[ \t]*\r?\n")
FRONTMATTER_END = re.compile(r"(?m)^---[ \t]*(?:\r?\n|\Z)")
CHAPTER_FILE = re.compile(r"chapter-([0-9]+)\.md")
PART_DIR = re.compile(r"part-([0-9]+)")
CHAPTER_CANDIDATE = re.compile(r"chapter[-_. \t0-9]", re.IGNORECASE)
PART_CANDIDATE = re.compile(r"part[-_. \t0-9]", re.IGNORECASE)
ARTIFACT = re.compile(
    r"[-_. ](?:samples?|copy|backup|bak)(?:[-_. (][^/]+)?\.md$|"
    r" \((?:[0-9]+|copy(?: [0-9]+)?)\)\.md$",
    re.IGNORECASE,
)
CHAPTER_LABEL = re.compile(r"chapter[ \t]+([0-9]+)\b(.*)", re.IGNORECASE | re.DOTALL)
LINE_BREAK = re.compile(r"\r\n|\r|\n")
SOURCE_LINES = re.compile(r"(?<=\n)|(?<=\r)(?!\n)")
BOUNDARY_LABEL = "Wyrd compilation boundary"
MARKDOWN = MarkdownIt("commonmark") if MarkdownIt is not None else None
STATUSES = {"complete", "pending", "partial", "error", "revision_needed"}
READY_REVIEWS = {"passed", "accepted_with_issues"}
REVIEW_STATUSES = READY_REVIEWS | {"pending", "revision_needed"}
QUALITY_IDENTITY = re.compile(
    r"Chapter ([1-9][0-9]*) quality (passed|accepted_with_issues); body SHA-256: ([0-9a-fA-F]{64})"
)
RESERVED_QUALITY_IDENTITY = re.compile(
    r"Chapter[ \t]+(\S+)[ \t]+quality[ \t]+(?:[^ \t;\r\n]+[ \t]*)?;?[ \t]*body[ \t]+SHA-?256\b",
    re.IGNORECASE,
)


def mode(path: Path) -> int:
    try:
        return path.lstat().st_mode
    except FileNotFoundError:
        return 0


def read_file(path: Path) -> bytes:
    if not stat.S_ISREG(mode(path)):
        raise CompileError(f"{path}: expected a regular file, not a symlink or missing input")
    # Do not follow a symlink substituted after the file type check.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise CompileError(f"{path}: expected a regular file")
        return source.read()


def read_text(path: Path) -> str:
    try:
        text = read_file(path).decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CompileError(f"{path}: expected UTF-8 text") from exc
    if "\0" in text:
        raise CompileError(f"{path}: unexpected NUL byte")
    return text


def frontmatter(path: Path) -> tuple[dict, str]:
    class UniqueSafeLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            mapping = super().construct_mapping(node, deep=deep)
            if len(mapping) != len(node.value):
                raise yaml.YAMLError("duplicate YAML mapping key")
            return mapping

    text = read_text(path)
    opening = FRONTMATTER_START.match(text)
    closing = FRONTMATTER_END.search(text, opening.end()) if opening else None
    if not closing:
        raise CompileError(f"{path}: missing delimited YAML frontmatter")
    try:
        fields = yaml.load(text[opening.end():closing.start()], Loader=UniqueSafeLoader)
    except yaml.YAMLError as exc:
        raise CompileError(f"{path}: invalid YAML frontmatter: {exc}") from exc
    if not isinstance(fields, dict):
        raise CompileError(f"{path}: YAML frontmatter must be a mapping")
    return fields, text[closing.end():]


def text_field(fields: dict, key: str, path: Path) -> str:
    value = fields.get(key)
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise CompileError(f"{path}: {key} must be nonempty single-line text")
    return value.strip()


def positive_int(value) -> bool:
    return type(value) is int and value > 0


def output_name(title: str) -> str:
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")
    filename = f"{slug}-FULL.md"
    if not slug or len(filename) > 255:
        raise CompileError("PLAN.md: title cannot produce a safe output filename")
    return filename


def read_metadata(path: Path, total: int) -> dict:
    def unique_object(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON object key")
        return result

    def reject_constant(value):
        raise ValueError(f"invalid JSON constant {value}")

    try:
        data = json.loads(
            read_text(path), object_pairs_hook=unique_object, parse_constant=reject_constant
        )
    except (ValueError, RecursionError) as exc:
        raise CompileError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise CompileError(f"{path}: expected a JSON object")
    for key in ("completed_chapters", "word_count", "total_chapters"):
        if key not in data or (key == "total_chapters" and data[key] is None):
            continue
        if type(data[key]) is not int or data[key] < (1 if key == "total_chapters" else 0):
            raise CompileError(f"{path}: invalid {key} count")
    incomplete = data.get("incomplete_chapters", [])
    if not isinstance(incomplete, list) or any(
        not positive_int(number) or number > total for number in incomplete
    ):
        raise CompileError(f"{path}: incomplete_chapters must list planned chapter numbers")
    legacy_numbers = data.get("legacy_chapter_numbers", {})
    if not isinstance(legacy_numbers, dict):
        raise CompileError(f"{path}: legacy_chapter_numbers must map part paths to chapter numbers")
    for target, number in legacy_numbers.items():
        if not positive_int(number) or number > total:
            raise CompileError(f"{path}: invalid global chapter number for legacy target {target!r}")
    return data


def review_identities(notes: object) -> dict[int, tuple[str, str]]:
    if not isinstance(notes, list) or any(not isinstance(note, str) for note in notes):
        raise CompileError("metadata.json: generation_notes must be an array of strings")
    latest = {}
    for index, note in enumerate(notes, start=1):
        match = QUALITY_IDENTITY.fullmatch(note)
        if match:
            latest[int(match[1])] = (match[2], match[3].lower())
        elif reserved := RESERVED_QUALITY_IDENTITY.match(note.lstrip(" \t")):
            raise CompileError(
                f"metadata.json: generation_notes entry {index} has a malformed "
                f"quality body SHA-256 record for Chapter {reserved[1]}"
            )
    return latest


def numbered_paths(root: Path) -> list[tuple[int | None, int, Path]]:
    """Discover one layout, ignoring only non-candidates and named artifacts."""
    layouts = {}
    for base in (root, root / "chapters"):
        kind = mode(base)
        if not kind:
            continue
        if not stat.S_ISDIR(kind):
            raise CompileError(f"{base}: expected a directory, not a symlink")

        def scan(directory: Path, part: int | None) -> None:
            for path in sorted(directory.iterdir()):
                lower_name = path.name.lower()
                if (not CHAPTER_CANDIDATE.match(path.name) or not lower_name.endswith(".md")
                        or lower_name.endswith("-full.md") or ARTIFACT.search(path.name)):
                    continue
                match = CHAPTER_FILE.fullmatch(path.name)
                if (not match or int(match[1]) == 0
                        or (base != root and len(match[1]) < 2)):
                    raise CompileError(f"{path}: invalid chapter filename or number")
                layouts.setdefault((base, part is not None), []).append(
                    (part, int(match[1]), path)
                )

        scan(base, None)
        parts = set()
        for path in sorted(base.iterdir()):
            if not PART_CANDIDATE.match(path.name):
                continue
            kind = mode(path)
            # A root output or a Markdown planning note can also start with "part-".
            if path.suffix.lower() == ".md" and not stat.S_ISDIR(kind):
                continue
            match = PART_DIR.fullmatch(path.name)
            if not match or int(match[1]) == 0:
                raise CompileError(f"{path}: invalid part number")
            part = int(match[1])
            if part in parts:
                raise CompileError(f"{path}: duplicate part number {part}")
            parts.add(part)
            if not stat.S_ISDIR(kind):
                raise CompileError(f"{path}: expected a part directory, not a symlink")
            scan(path, part)

    if len(layouts) > 1:
        locations = ", ".join(
            str(files[0][2].relative_to(root)) for files in layouts.values()
        )
        raise CompileError(f"Ambiguous mixed chapter layouts: {locations}")
    return sorted(next(iter(layouts.values()), []), key=lambda entry: (entry[0] or 0, entry[1]))


@dataclass(frozen=True)
class Chapter:
    part: int | None
    title: str
    prose: str
    words: int
    blockers: tuple[str, ...]


def heading_details(label: str, title: str) -> tuple[int, str] | None:
    match = CHAPTER_LABEL.fullmatch(label)
    if not match:
        return None
    tail = match[2].strip()
    # Keep nonstructural headings such as "Chapter 2 of the almanac".
    if tail and tail[0] not in ":-–—" and tail != title:
        return None
    return int(match[1]), tail.lstrip(":-–—").strip()


def chapter_prose(path: Path, body: str, number: int, title: str) -> str:
    # Parse the same blank-line join used by render; an open block can swallow the
    # next chapter heading even if parsing the chapter alone succeeds at EOF.
    prefix = body + "\n\n"
    tokens = MARKDOWN.parse(f"{prefix}# {BOUNDARY_LABEL}\n")
    boundary_line = len(LINE_BREAK.findall(prefix))
    if (
        len(tokens) < 3
        or tokens[-3].type != "heading_open"
        or tokens[-3].level != 0
        or tokens[-3].map != [boundary_line, boundary_line + 1]
        or tokens[-2].content != BOUNDARY_LABEL
    ):
        raise CompileError(f"{path}: unclosed Markdown fence or block hides the next chapter heading")

    prose = body
    for index, token in enumerate(tokens[:-3]):
        if token.type != "heading_open" or token.level != 0:
            continue
        heading = heading_details(tokens[index + 1].content, title)
        if heading is None:
            continue
        # Token line maps refer to normalized Markdown; slice original lines
        # instead so CR, CRLF and LF in the saved prose remain unchanged.
        start, end = token.map
        lines = SOURCE_LINES.split(body, maxsplit=end)
        if index != 0 or any(line.strip() for line in lines[:start]):
            raise CompileError(f"{path}: unexpected chapter heading inside chapter prose")
        heading_number, heading_title = heading
        if heading_number != number or (heading_title and heading_title != title):
            raise CompileError(f"{path}: opening chapter heading does not match local frontmatter")
        prose = "".join(lines[end:])
    return prose


def read_chapter(
    path: Path, part: int | None, number: int, identity: tuple[str, str] | None,
) -> Chapter:
    fields, prose = frontmatter(path)
    declared = fields.get("chapter_number")
    if not positive_int(declared) or declared != number:
        raise CompileError(f"{path}: chapter_number {declared!r} does not match filename {number}")
    if fields.get("phase") == "prose-sampling":
        raise CompileError(f"{path}: a sample cannot occupy a manuscript filename")
    title = text_field(fields, "chapter_title", path)
    blockers = []
    for key, valid, ready in (
        ("status", STATUSES, {"complete"}),
        ("quality_review_status", REVIEW_STATUSES, READY_REVIEWS),
    ):
        if key not in fields:
            continue
        state = fields[key]
        if not isinstance(state, str) or state not in valid:
            raise CompileError(f"{path}: invalid {key}: {state!r}")
        if state not in ready:
            blockers.append(f"{key}={state}")
    review = fields.get("quality_review_status")
    if "quality_checked" in fields:
        checked = fields["quality_checked"]
        if type(checked) is not bool:
            raise CompileError(f"{path}: quality_checked must be a boolean")
        if review is not None and checked != (review == "passed"):
            expected = "true" if review == "passed" else "false"
            raise CompileError(
                f"{path}: quality_review_status {review!r} requires quality_checked: {expected}"
            )
        if not checked and review != "accepted_with_issues":
            blockers.append("quality_checked=false without an accepted review")
    if identity is not None:
        verdict, digest = identity
        if review in READY_REVIEWS and review != verdict:
            raise CompileError(
                f"{path}: quality_review_status {review!r} conflicts with the latest "
                f"metadata.json quality verdict {verdict!r}"
            )
        # frontmatter preserves the original UTF-8 body and line endings.
        if sha256(prose.encode("utf-8")).hexdigest() != digest:
            blockers.append("stale review body SHA-256 (fresh review required)")

    prose = chapter_prose(path, prose, number, title)
    words = sum(any(char.isalnum() for char in token) for token in prose.split())
    if not words:
        raise CompileError(f"{path}: empty chapter prose")
    return Chapter(part, title, prose, words, tuple(blockers))


def chapter_map(
    root: Path, total: int, legacy_numbers: dict[str, int], identities: dict[int, tuple[str, str]],
) -> dict[int, Chapter]:
    paths = numbered_paths(root)
    part_paths = {path.relative_to(root).as_posix() for part, _, path in paths if part is not None}
    if unknown := legacy_numbers.keys() - part_paths:
        raise CompileError(
            f"metadata.json: legacy chapter target is not an existing part chapter: {min(unknown)!r}"
        )
    chapters = {}
    previous_global = 0
    seen_local = set()
    for part, local, path in paths:
        number = legacy_numbers.get(path.relative_to(root).as_posix(), local)
        chapter = read_chapter(path, part, local, identities.get(number))
        if (part, local) in seen_local:
            raise CompileError(f"{path}: duplicate local chapter {local} in the same part or layout")
        seen_local.add((part, local))
        if number in chapters:
            raise CompileError(f"{path}: duplicate global chapter {number}")
        if number > total:
            raise CompileError(f"{path}: chapter {number} is outside the plan (1–{total})")
        if number < previous_global:
            raise CompileError(f"{path}: global chapter {number} is out of sequence in part/chapter order")
        chapters[number] = chapter
        previous_global = number
    return chapters


def markdown_label(text: str) -> str:
    return re.sub(r"([\\`*_\[\]<>#~&])", r"\\\1", text)


def render(
    title: str, story_format: str, total: int, chapters: dict[int, Chapter],
    gaps: dict[int, str], words: int,
) -> str:
    toc = ["## Table of Contents\n\n"]
    body = []
    toc_part = body_part = None
    for number in range(1, total + 1):
        chapter = chapters.get(number)
        if chapter and chapter.part != toc_part:
            toc_part = chapter.part
            toc.append(f"\n### Part {toc_part}\n\n")
        if number in gaps:
            note = "; part unknown" if chapter is None and toc_part is not None else ""
            toc.append(f"- Chapter {number} — {gaps[number]}{note}\n")
            continue
        if chapter.part != body_part:
            body_part = chapter.part
            body.append(f"## Part {body_part}\n\n")
        label = f"Chapter {number}: {markdown_label(chapter.title)}"
        anchor = f"wyrd-chapter-{number}"
        toc.append(f"- [{label}](#{anchor})\n")
        level = "###" if chapter.part is not None else "##"
        # Keep the source prose verbatim, with framing newlines outside it.
        body.append(f'<a id="{anchor}"></a>\n\n{level} {label}\n\n{chapter.prose}\n\n')
    summary = (
        f"# {markdown_label(title)}\n\n"
        f"**Format:** {markdown_label(story_format)}\n\n"
        f"**Total Chapters:** {total - len(gaps)}\n\n"
        f"**Word Count:** ~{words}\n\n"
    )
    if gaps:
        summary += f"**Partial manuscript:** {total - len(gaps)} of {total} planned chapters.\n\n"
    return summary + "\n".join(["".join(toc), "".join(body)])


def publish(path: Path, content: bytes) -> None:
    with NamedTemporaryFile(dir=path.parent, prefix=".wyrd-compile-") as draft:
        draft.write(content)
        draft.flush()
        os.fsync(draft.fileno())
        try:
            os.link(draft.name, path)
        except FileExistsError:
            if not stat.S_ISREG(mode(path)) or read_file(path) != content:
                raise CompileError(f"{path}: output already exists; refusing to overwrite")


def compile_story(root: Path, allow_partial: bool) -> Path:
    if not stat.S_ISDIR(mode(root)):
        raise CompileError(f"{root}: expected a story directory, not a symlink")
    root = root.resolve(strict=True)
    plan = root / "PLAN.md"
    fields, _ = frontmatter(plan)
    title = text_field(fields, "title", plan)
    story_format = text_field(fields, "format", plan)
    total = fields.get("total_chapters")
    if not positive_int(total):
        raise CompileError(f"{plan}: total_chapters must be a positive integer")
    output = root / output_name(title)
    metadata = read_metadata(root / "metadata.json", total)
    identities = review_identities(metadata.get("generation_notes", []))
    chapters = chapter_map(root, total, metadata.get("legacy_chapter_numbers", {}), identities)

    incomplete = set(metadata.get("incomplete_chapters", []))
    gaps = {}
    words = 0
    for number in range(1, total + 1):
        chapter = chapters.get(number)
        if chapter is None:
            gaps[number] = "missing"
            continue
        blockers = list(chapter.blockers)
        if number in incomplete:
            blockers.append("metadata marks chapter incomplete")
        if blockers:
            gaps[number] = f"unready ({'; '.join(blockers)})"
        else:
            words += chapter.words
    for key, actual in (
        ("total_chapters", total), ("completed_chapters", total - len(gaps)), ("word_count", words),
        ("story_title", title), ("title", title), ("format", story_format),
    ):
        recorded = metadata.get(key)
        if recorded is not None and recorded != actual:
            print(f"Warning: metadata.json {key} disagrees with the plan or manuscript.",
                  file=sys.stderr)
    for number, reason in gaps.items():
        print(f"Chapter {number}: {reason}", file=sys.stderr)
    if gaps and not allow_partial:
        raise CompileError("Manuscript is incomplete; use --allow-partial only to approve gaps")
    if not words:
        raise CompileError("No ready chapter prose to compile")

    publish(output, render(title, story_format, total, chapters, gaps, words).encode("utf-8"))
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story_dir", type=Path)
    parser.add_argument(
        "--allow-partial", action="store_true", help="show gaps for missing or unready chapters"
    )
    args = parser.parse_args()
    missing = [pin for module, pin in (
        (yaml, "PyYAML==6.0.3"), (MARKDOWN, "markdown-it-py==4.4.0 (and mdurl==0.1.2)")
    ) if module is None]
    if missing:
        print(f"Error: missing compiler dependencies: {', '.join(missing)}. "
              "See the Wyrd README for environment setup.", file=sys.stderr)
        return 1
    try:
        output = compile_story(args.story_dir, args.allow_partial)
    except (CompileError, OSError, ValueError, RecursionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
