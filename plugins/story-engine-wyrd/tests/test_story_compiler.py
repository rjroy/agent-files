"""Behavioral checks for the story compiler CLI using synthetic manuscripts."""

from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest
from markdown_it import MarkdownIt


CLI = Path(__file__).resolve().parents[1] / "skills/story-compiler/scripts/compile_story.py"
OUTPUT = "the-clockwork-harbor-FULL.md"
CHAPTER_TWO = r"\bchapters?[\s:#(\[-]+0?2\b"
CONTENTS_HEADING = r"(?im)^[ \t]*(?:#+[ \t]+)?(?:table of contents|contents)[ \t]*$"
MISSING = r"\b(?:missing|absent|not (?:found|present|available)|unavailable|no file)\b"
UNREADY = (
    r"\b(?:unready|not (?:ready|complete|publishable)|incomplete|pending|partial|error|"
    r"revision(?:[ _-]+needed)?|needs revision|draft|failed|not accepted)\b"
)
OMITTED = r"\b(?:gap|omitted|excluded|skipped|not included)\b"


def write(root: Path, relative: str, text: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def story(tmp_path: Path, total: int) -> Path:
    root = tmp_path / "story with spaces"
    write(
        root,
        "PLAN.md",
        f'---\ntitle: "The Clockwork Harbor!"\nformat: Epic\ntotal_chapters: {total}\n---\n',
    )
    # These intentionally stale counters must not drive output or readiness.
    write(root, "metadata.json", json.dumps({"completed_chapters": 0, "word_count": 9999}))
    return root


def chapter(
    root: Path,
    relative: str,
    number: int,
    prose: str,
    state: str = "",
    *,
    heading: bool = True,
    title: str | None = None,
) -> Path:
    title = title or f"Watch {number}"
    body = f"# Chapter {number}: {title}\n\n{prose}" if heading else prose
    return write(
        root,
        relative,
        f"---\nchapter_number: {number}\nchapter_title: {json.dumps(title)}\n"
        f"word_count: 9998\n{state}---\n\n{body}\n",
    )


def quality_note(number: int, verdict: str, body: bytes) -> str:
    return f"Chapter {number} quality {verdict}; body SHA-256: {sha256(body).hexdigest()}"


def run_compiler(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    assert CLI.is_file(), f"Missing story compiler CLI: {CLI}"
    return subprocess.run(
        [sys.executable, str(CLI), str(root), *args],
        cwd=root.parent,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


def diagnostics(result: subprocess.CompletedProcess[str]) -> str:
    return f"{result.stdout}\n{result.stderr}".strip()


def snapshot(root: Path) -> dict[str, bytes | Path | None]:
    contents: dict[str, bytes | Path | None] = {}
    for path in root.rglob("*"):
        name = str(path.relative_to(root))
        if path.is_symlink():
            contents[name] = path.readlink()
        elif path.is_file():
            contents[name] = path.read_bytes()
        else:
            contents[name] = None
    return contents


def assert_refused(root: Path, *args: str, diagnostic: tuple[str, ...]) -> None:
    before = snapshot(root.parent)
    result = run_compiler(root, *args)
    message = diagnostics(result)
    assert result.returncode > 0, f"Expected a clean refusal, got {result.returncode}: {message}"
    assert not re.search(r"traceback|unhandled exception|fatal python error", message, re.I), message
    for clue in diagnostic:
        assert re.search(clue, message, re.I), f"Expected diagnostic matching {clue!r}: {message}"
    assert snapshot(root.parent) == before


def compile_story(root: Path, *args: str) -> str:
    before = snapshot(root.parent)
    result = run_compiler(root, *args)
    assert result.returncode == 0, diagnostics(result)
    output = root / OUTPUT
    assert output.is_file() and not output.is_symlink()
    content = output.read_bytes()
    before.setdefault(str(output.relative_to(root.parent)), content)
    assert snapshot(root.parent) == before
    return content.decode("utf-8")


def table_of_contents(text: str, first_chapter_start: int) -> str:
    title_page_and_toc = text[:first_chapter_start]
    heading = re.search(CONTENTS_HEADING, title_page_and_toc)
    assert heading is not None, "No table of contents before the first chapter"
    return title_page_and_toc[heading.end():]


class RenderedNavigation(HTMLParser):
    """Collect rendered links and headings with their explicit anchor targets."""

    def __init__(self) -> None:
        super().__init__()
        self.entries: list[tuple[str, str | None, str]] = []
        self.targets: list[str] = []
        self._anchor: str | None = None
        self._capture: tuple[str, str | None, list[str]] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = dict(attrs)
        anchor = fields.get("id") or (fields.get("name") if tag == "a" else None)
        if anchor:
            self.targets.append(anchor)
            self._anchor = anchor
        href = fields.get("href") or ""
        if tag == "a" and href.startswith("#"):
            self._capture = (tag, href[1:], [])
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._capture = (tag, self._anchor, [])

    def handle_data(self, data: str) -> None:
        if self._capture:
            self._capture[2].append(data)
        if data.strip():
            # A separate anchor must precede the heading without intervening content.
            self._anchor = None

    def handle_endtag(self, tag: str) -> None:
        if self._capture and self._capture[0] == tag:
            _, target, parts = self._capture
            self.entries.append((tag, target, "".join(parts)))
            self._capture = None


def chapter_links(text: str, headings: list[re.Match[str]]) -> list[str]:
    rendered = RenderedNavigation()
    rendered.feed(MarkdownIt("commonmark").render(text))
    chapters = [
        (index, target, label) for index, (tag, target, label) in enumerate(rendered.entries)
        if tag != "a" and label.startswith("Chapter ")
    ]
    assert [int(label.split()[1].rstrip(":")) for _, _, label in chapters] == [
        int(heading[1]) for heading in headings
    ]
    links = [(target, label) for tag, target, label in rendered.entries[:chapters[0][0]] if tag == "a"]
    assert links == [(target, label) for _, target, label in chapters]
    targets = [target for target, _ in links]
    assert len(set(targets)) == len(targets)
    assert all(target and rendered.targets.count(target) == 1 for target in targets)
    return [label for _, label in links]


def test_compiles_numeric_parts_and_chapters_with_linked_toc(tmp_path: Path) -> None:
    root = story(tmp_path, 10)
    special_prose = (
        'The *bell* rang.\n\n***\n\n> "I heard it."\n\n---\n\nWe remained.\n\n'
        '```markdown\n<a id="inside-fence"></a>\n```'
    )
    punctuated_title = "Watch Two: Who's There? ]"
    for number in range(10, 0, -1):
        part = 10 if number == 10 else 2
        chapter(
            root,
            f"chapters/part-{part}/chapter-{number:02}.md",
            number,
            special_prose if number == 2 else f"Lookout marked station {number}.",
            title=punctuated_title if number == 2 else None,
        )

    text = compile_story(root)
    assert "The Clockwork Harbor!" in text
    headings = list(re.finditer(r"(?m)^#+\s+Chapter\s+(\d+)\b[^\n]*", text))
    assert [int(heading[1]) for heading in headings] == list(range(1, 11))
    toc = table_of_contents(text, headings[0].start())
    assert re.search(
        r"(?is)\bpart\s+2\b.*\[chapter\s+0?1\b.*\bpart\s+10\b.*\[chapter\s+10\b", toc
    )
    links = chapter_links(text, headings)
    assert punctuated_title in links[1]
    assert special_prose in text
    assert "chapter_number:" not in text


@pytest.mark.parametrize(
    "legacy_state", ["", "status: complete\nquality_review_status: passed\n"],
    ids=["no-review-fields", "no-quality-checked-flag"],
)
def test_computes_counts_and_accepts_legacy_and_reviewed_chapters(
    tmp_path: Path, legacy_state: str
) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, "Rain covered the road.", legacy_state)
    chapter(
        root,
        "chapters/chapter-02.md",
        2,
        "Mira kept walking.",
        "status: complete\nquality_review_status: accepted_with_issues\nquality_checked: false\n",
    )

    text = compile_story(root)
    summary = text.split("Table of Contents", 1)[0].replace("*", "")
    assert re.search(r"(?im)^\s*total chapters\s*:?\s*2\b", summary)
    assert re.search(r"(?im)^\s*word count\s*:?\s*~?\s*7\b", summary)
    assert "Rain covered the road." in text
    assert "Mira kept walking." in text


@pytest.mark.parametrize("args", [(), ("--allow-partial",)], ids=["default", "allow-partial"])
@pytest.mark.parametrize(
    ("review", "checked"),
    [
        pytest.param("passed", "false", id="passed-but-unchecked"),
        pytest.param("accepted_with_issues", "true", id="accepted-but-checked"),
    ],
)
def test_contradictory_review_record_cannot_publish(
    story_with_ready_chapter: Path, args: tuple[str, ...], review: str, checked: str
) -> None:
    chapter(
        story_with_ready_chapter,
        "chapters/chapter-02.md",
        2,
        "Mira kept walking.",
        f"status: complete\nquality_review_status: {review}\nquality_checked: {checked}\n",
    )

    assert_refused(
        story_with_ready_chapter, *args,
        diagnostic=(CHAPTER_TWO, r"\b(?:quality_checked|quality_review_status|review)\b"),
    )


@pytest.mark.parametrize(
    "state",
    [
        None,
        "status: partial\n",
        "status: error\n",
        "status: revision_needed\n",
        "status: complete\nquality_review_status: pending\n",
        "status: complete\nquality_review_status: revision_needed\n",
    ],
    ids=["missing", "partial", "error", "status-revision", "quality-pending", "quality-revision"],
)
def test_partial_output_omits_unready_prose_and_marks_gap(tmp_path: Path, state: str | None) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, "Keep this passage.")
    if state is not None:
        chapter(root, "chapters/chapter-02.md", 2, "Do not publish this draft.", state)
    reason = MISSING if state is None else UNREADY
    assert_refused(root, diagnostic=(CHAPTER_TWO, reason))
    assert_partial_gap(root, "Keep this passage.", "Do not publish this draft.", reason)


def assert_partial_gap(root: Path, ready: str, omitted: str, reason: str = UNREADY) -> None:
    text = compile_story(root, "--allow-partial")
    assert ready in text
    assert omitted not in text
    first_chapter = re.search(r"(?m)^#+\s+Chapter\s+0?1\b", text)
    assert first_chapter is not None, "Ready chapter is missing its manuscript heading"
    toc = table_of_contents(text, first_chapter.start())
    gap_entries = [line for line in toc.splitlines() if re.search(CHAPTER_TWO, line, re.I)]
    assert any(re.search(rf"{reason}|{OMITTED}", line, re.I) for line in gap_entries), (
        f"TOC does not explain the gap for chapter 2:\n{toc}"
    )
    assert not re.search(r"\[Chapter\s+0?2\b[^\]]*\]\(#", toc, re.IGNORECASE)


@pytest.fixture
def story_with_ready_chapter(tmp_path: Path) -> Path:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, "This chapter is ready.")
    return root


@pytest.mark.parametrize("partial", [False, True], ids=["default", "allow-partial"])
@pytest.mark.parametrize("stale", [True, False], ids=["latest-stale", "unchecked-legacy"])
def test_review_identity_does_not_publish_unready_prose(
    story_with_ready_chapter: Path, partial: bool, stale: bool
) -> None:
    root = story_with_ready_chapter
    prose = "Mira kept waiting."
    state = "status: complete\n"
    if stale:
        state += "quality_review_status: passed\nquality_checked: true\n"
    else:
        state += "quality_checked: false\n"
    source = chapter(root, "chapters/chapter-02.md", 2, prose, state)
    if stale:
        # Both versions have three words and the same byte length: only their digest differs.
        body = source.read_bytes().split(b"\n---\n", 1)[1]
        notes = [
            quality_note(2, "passed", body),
            quality_note(2, "passed", body.replace(b"waiting", b"walking")),
        ]
        write(root, "metadata.json", json.dumps({"generation_notes": notes}))

    if partial:
        assert_partial_gap(root, "This chapter is ready.", prose)
    else:
        reason = r"stale|digest|sha-256|changed" if stale else r"quality_checked|unchecked"
        assert_refused(root, diagnostic=(CHAPTER_TWO, rf"{UNREADY}|{reason}"))


def test_latest_matching_accepted_identity_ignores_yaml_edits_and_unrelated_notes(
    story_with_ready_chapter: Path,
) -> None:
    root = story_with_ready_chapter
    prose = "Míra kept waiting.\n\nThe bell rang."
    source = chapter(
        root, "chapters/chapter-02.md", 2, prose,
        "status: complete\nquality_review_status: accepted_with_issues\nquality_checked: false\n",
    )
    source.write_bytes(source.read_bytes().replace(b"\n", b"\r\n"))
    yaml_header, delimiter, body = source.read_bytes().partition(b"\r\n---\r\n")
    notes = [
        quality_note(2, "accepted_with_issues", body.replace(b"waiting", b"walking")),
        quality_note(2, "accepted_with_issues", body),
        "Chapter 2 quality follow-up noted for the next session.",
    ]
    write(root, "metadata.json", json.dumps({"generation_notes": notes}))
    source.write_bytes(yaml_header.replace(b"word_count: 9998", b"word_count: 6") + delimiter + body)

    text = compile_story(root)
    assert "This chapter is ready." in text
    assert prose.replace("\n", "\r\n") in text


def test_matching_review_identity_does_not_approve_pending_chapter(
    story_with_ready_chapter: Path,
) -> None:
    root = story_with_ready_chapter
    prose = "Mira kept waiting."
    source = chapter(
        root, "chapters/chapter-02.md", 2, prose,
        "status: pending\nquality_review_status: pending\nquality_checked: false\n",
    )
    body = source.read_bytes().split(b"\n---\n", 1)[1]
    write(root, "metadata.json", json.dumps({"generation_notes": [quality_note(2, "passed", body)]}))

    assert_partial_gap(root, "This chapter is ready.", prose)


@pytest.mark.parametrize("malformed", [True, False], ids=["malformed-digest", "conflicting-verdict"])
def test_invalid_review_identity_is_not_a_partial_gap(
    story_with_ready_chapter: Path, malformed: bool
) -> None:
    root = story_with_ready_chapter
    source = chapter(
        root, "chapters/chapter-02.md", 2, "Mira kept waiting.",
        "status: complete\nquality_review_status: passed\nquality_checked: true\n",
    )
    body = source.read_bytes().split(b"\n---\n", 1)[1]
    latest = (
        "Chapter 2 quality passed; body SHA-256: not-a-digest"
        if malformed else quality_note(2, "accepted_with_issues", body)
    )
    notes = [quality_note(2, "passed", body), latest]
    write(root, "metadata.json", json.dumps({"generation_notes": notes}))

    clue = r"sha-256|digest|generation_notes" if malformed else r"review|verdict|accepted_with_issues"
    assert_refused(root, "--allow-partial", diagnostic=(CHAPTER_TWO, clue))


@pytest.mark.parametrize(
    ("path", "content", "clue"),
    [
        pytest.param("PLAN.md", "---\ntitle: [\n---\n", r"\bplan\.md\b", id="plan-frontmatter"),
        pytest.param(
            "metadata.json", '{"completed_chapters":', r"\bmetadata\.json\b", id="metadata-json",
        ),
        pytest.param(
            "chapters/chapter-02.md", "---\nchapter_number: [\n---\n\nMalformed chapter.\n",
            CHAPTER_TWO, id="chapter-frontmatter",
        ),
    ],
)
def test_malformed_document_is_not_a_partial_gap(
    story_with_ready_chapter: Path, path: str, content: str, clue: str
) -> None:
    write(story_with_ready_chapter, path, content)
    assert_refused(story_with_ready_chapter, "--allow-partial", diagnostic=(clue,))


@pytest.mark.parametrize(
    ("filename", "number", "prose", "clue"),
    [
        pytest.param(
            "chapter-02.md", 2, " \n", r"\b(?:empty|blank|no prose|no content|no body)\b",
            id="empty-prose",
        ),
        pytest.param(
            "chapter-two.md", 2, "Invalid file number.", r"\bchapter-two\.md\b",
            id="invalid-number",
        ),
        pytest.param(
            "chapter-02.md", 1, "Mismatched file number.", CHAPTER_TWO, id="mismatched-number",
        ),
        pytest.param(
            "chapter-03.md", 3, "Beyond the plan.", r"\bchapters?[\s:#-]+0?3\b",
            id="out-of-range-number",
        ),
    ],
)
def test_invalid_chapter_is_not_a_partial_gap(
    story_with_ready_chapter: Path, filename: str, number: int, prose: str, clue: str
) -> None:
    chapter(story_with_ready_chapter, f"chapters/{filename}", number, prose)
    assert_refused(story_with_ready_chapter, "--allow-partial", diagnostic=(clue,))


def test_refuses_duplicate_chapter_across_parts(tmp_path: Path) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/part-2/chapter-01.md", 1, "First copy.")
    chapter(root, "chapters/part-10/chapter-01.md", 1, "Second copy.")

    assert_refused(root, "--allow-partial", diagnostic=(r"\b(?:duplicat\w*|conflict\w*|multiple)\b",))


def test_refuses_ambiguous_root_copy(story_with_ready_chapter: Path) -> None:
    chapter(story_with_ready_chapter, "chapter-1.md", 1, "Legacy duplicate.")

    assert_refused(
        story_with_ready_chapter, "--allow-partial",
        diagnostic=(r"\b(?:ambigu\w*|duplicat\w*|conflict\w*|mixed|multiple)\b",),
    )


def test_refuses_source_symlink(tmp_path: Path, story_with_ready_chapter: Path) -> None:
    outside = chapter(tmp_path, "outside.md", 2, "Not a story input.")
    (story_with_ready_chapter / "chapters/chapter-02.md").symlink_to(outside)

    assert_refused(
        story_with_ready_chapter, "--allow-partial",
        diagnostic=(r"\b(?:symlink|symbolic link|outside|escap\w*)\b",),
    )


def test_root_legacy_input_is_supported_but_existing_output_is_protected(tmp_path: Path) -> None:
    root = story(tmp_path, 1)
    source = chapter(root, "chapter-1.md", 1, "Original manuscript.", heading=False)
    output = root / OUTPUT
    assert "Original manuscript." in compile_story(root)
    compile_story(root)

    original = source.read_text(encoding="utf-8")
    source.write_text(original.replace("Original", "Revised"), encoding="utf-8")
    assert_refused(root, diagnostic=(r"\b(?:exists|existing|overwrit\w*|clobber\w*)\b",))
    assert "Original manuscript." in output.read_text(encoding="utf-8")


def test_output_symlink_cannot_overwrite_an_external_file(tmp_path: Path) -> None:
    root = story(tmp_path, 1)
    chapter(root, "chapters/chapter-01.md", 1, "Ready to publish.")
    outside = write(tmp_path, "external.md", "Existing external work.\n")
    output = root / OUTPUT
    output.symlink_to(outside)

    assert_refused(root, diagnostic=(r"\b(?:exists|existing|overwrit\w*|symlink|symbolic link)\b",))
    assert output.is_symlink()
    assert outside.read_text(encoding="utf-8") == "Existing external work.\n"


@pytest.mark.parametrize(
    ("first", "second", "malformed_component"),
    [
        ("chapter-01.md", "chapter_02.md", "chapter_02.md"),
        ("chapter-01.md", "chapter02.md", "chapter02.md"),
        ("part-1/chapter-01.md", "part_2/chapter-02.md", "part_2"),
    ],
    ids=["chapter-underscore", "chapter-no-separator", "part-underscore"],
)
def test_malformed_manuscript_paths_are_not_missing_chapters(
    tmp_path: Path, first: str, second: str, malformed_component: str
) -> None:
    root = story(tmp_path, 2)
    chapter(root, f"chapters/{first}", 1, "The watch ended.")
    chapter(root, f"chapters/{second}", 2, "The bell rang.")

    assert_refused(root, "--allow-partial", diagnostic=(re.escape(malformed_component),))


@pytest.mark.parametrize(
    "prose",
    [
        "# Chapter 1: Watch 1",
        "The watch ended.\n\n# Chapter 2: Watch 2\n\nThe bell rang early.",
        "Chapter 1: Watch 1\n------------------",
        "The watch ended.\n\nChapter 2: Watch 2\n------------------\n\nThe bell rang early.",
    ],
    ids=[
        "duplicate-heading-without-prose", "embedded-next-chapter",
        "setext-duplicate-without-prose", "setext-embedded-next-chapter",
    ],
)
def test_refuses_structural_chapter_headings_in_prose(tmp_path: Path, prose: str) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, prose)
    chapter(root, "chapters/chapter-02.md", 2, "The bell rang at dawn.")

    assert_refused(root, "--allow-partial", diagnostic=(r"chapter|heading|prose",))


@pytest.mark.parametrize(
    "fence",
    [
        "````markdown\nExample\n```",
        "~~~markdown\nExample\n```",
        "- An example:\n  ```\n  Literal text.\n\n"
        "Dedented prose ends the list and its fence.\n\n```\nThis new fence never closes.",
        "The watch stopped.\r\r```\rThis fence never closes.",
    ],
    ids=[
        "short-backtick-closer", "wrong-marker-tilde-closer",
        "new-fence-after-dedented-list", "bare-cr-fence",
    ],
)
def test_refuses_fences_that_would_swallow_the_next_chapter(tmp_path: Path, fence: str) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, f"The bell rang.\n\n{fence}")
    chapter(root, "chapters/chapter-02.md", 2, "Mira lowered the lantern.")

    assert_refused(root, "--allow-partial", diagnostic=(r"fenc\w*|code block|unclosed",))


def test_preserves_scene_headings_and_literal_chapter_headings_in_closed_fences(
    tmp_path: Path,
) -> None:
    root = story(tmp_path, 2)
    prose = (
        "Under the quay\n--------------\n\nThe bell rang.\n\n"
        "````markdown\n# Chapter 2: Watch 2\n```\n# Chapter 1: Watch 1\n````\n\n"
        "~~~markdown\nChapter 2: Watch 2\n------------------\n~~~\n\n"
        "## At the stairs\n\nMira turned back."
    )
    chapter(root, "chapters/chapter-01.md", 1, prose)
    chapter(root, "chapters/chapter-02.md", 2, "Mira lowered the lantern.")

    text = compile_story(root)
    assert prose in text
    assert text.index(prose) < text.index("Mira lowered the lantern.")


@pytest.mark.parametrize(
    "prose",
    [
        "- An example:\n  ```\n  # Chapter 2: Watch 2\n\n"
        "Dedented prose ends the list and its fence.\n\n"
        "```\nA separate, closed fence.\n```\n\nMira turned back.",
        "The watch stopped.\r\r```\r# Chapter 2: Watch 2\r```\r\rMira turned back.",
    ],
    ids=["dedented-list-and-balanced-fence", "balanced-bare-cr-fence"],
)
def test_preserves_valid_markdown_at_chapter_boundary(tmp_path: Path, prose: str) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/chapter-01.md", 1, prose)
    chapter(root, "chapters/chapter-02.md", 2, "Mira lowered the lantern.")

    text = compile_story(root)
    assert prose in text
    assert text.index(prose) < text.index("Mira lowered the lantern.")


@pytest.mark.parametrize("base", ["chapters/", ""], ids=["nested-parts", "root-parts"])
def test_compiles_saved_part_local_numbers_without_renumbering_sources(
    tmp_path: Path, base: str
) -> None:
    root = story(tmp_path, 3)
    first = f"{base}part-1/chapter-01.md"
    second = f"{base}part-2/chapter-01.md"
    third = f"{base}part-2/chapter-02.md"
    prose = "The *bell* rang.\n\n***\n\n> Again."
    chapter(root, first, 1, "The watch ended.", title="First Watch")
    chapter(root, second, 1, prose, title="Second Watch")
    chapter(root, third, 2, "Mira lowered the lantern.", title="Last Watch")
    write(root, "metadata.json", json.dumps({"legacy_chapter_numbers": {second: 2, third: 3}}))

    text = compile_story(root)
    headings = list(re.finditer(r"(?m)^#+\s+Chapter\s+(\d+)\b[^\n]*", text))
    assert [int(heading[1]) for heading in headings] == [1, 2, 3]
    assert "Second Watch" in headings[1][0]
    assert "Last Watch" in headings[2][0]
    assert headings[1].end() < text.index(prose) < headings[2].start()
    chapter_links(text, headings)


def test_mapped_part_review_identity_uses_global_chapter_number(tmp_path: Path) -> None:
    root = story(tmp_path, 2)
    chapter(root, "chapters/part-1/chapter-01.md", 1, "The watch ended.")
    second = "chapters/part-2/chapter-01.md"
    prose = "Mira kept waiting."
    source = chapter(
        root, second, 1, prose,
        "status: complete\nquality_review_status: passed\nquality_checked: true\n",
    )
    body = source.read_bytes().split(b"\n---\n", 1)[1]
    write(root, "metadata.json", json.dumps({
        "legacy_chapter_numbers": {second: 2},
        "generation_notes": [quality_note(2, "passed", body.replace(b"waiting", b"walking"))],
    }))

    assert_partial_gap(root, "The watch ended.", prose)


@pytest.mark.parametrize(
    "mapping",
    [
        {"chapters/part-1/chapter-02.md": 2},
        {"chapters/part-2/chapter-02.md": 1},
        {"chapters/part-1/chapter-01.md": 2, "chapters/part-2/chapter-02.md": 1},
        {"chapters/part-2/chapter-02.md": 3, "chapters/part-2/chapter-03.md": 2},
        {"chapters/part-2/chapter-02.md": 4},
        {"chapters/part-2/chapter-02.md": True},
        {"chapters/part-2/../part-2/chapter-02.md": 2},
    ],
    ids=[
        "absent-target", "duplicate-global", "reversed-parts", "reversed-chapters",
        "out-of-range-global", "non-integer-global", "noncanonical-target",
    ],
)
def test_invalid_legacy_mapping_is_not_ignored(
    tmp_path: Path, mapping: dict[str, int | bool]
) -> None:
    root = story(tmp_path, 3)
    for part, number in [(1, 1), (2, 2), (2, 3)]:
        chapter(root, f"chapters/part-{part}/chapter-{number:02}.md", number, "The watch ended.")
    write(root, "metadata.json", json.dumps({"legacy_chapter_numbers": mapping}))

    assert_refused(root, "--allow-partial", diagnostic=(r"legacy|map|chapter|part",))


@pytest.mark.parametrize(
    ("declared", "heading_number"), [(2, 1), (1, 2)], ids=["frontmatter", "heading"]
)
def test_saved_mapping_does_not_excuse_inconsistent_local_identity(
    tmp_path: Path, declared: int, heading_number: int
) -> None:
    root = story(tmp_path, 2)
    first = "chapters/part-1/chapter-01.md"
    second = "chapters/part-2/chapter-01.md"
    chapter(root, first, 1, "The watch ended.")
    chapter(
        root, second, declared, f"# Chapter {heading_number}: The Bell\n\nThe bell rang.",
        heading=False, title="The Bell",
    )
    write(root, "metadata.json", json.dumps({"legacy_chapter_numbers": {second: 2}}))

    assert_refused(
        root, "--allow-partial", diagnostic=(r"chapter_number|heading|local|filename|mismatch",)
    )
