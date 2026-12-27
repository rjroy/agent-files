"""Structural checks for migrated skills, metadata, and file references."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
import pytest
import yaml


COLLECTION = Path(__file__).resolve().parents[1]
SKILLS = COLLECTION / "skills"
REPOSITORY_ROOT = COLLECTION.parents[1]
PROCEDURES = (
    REPOSITORY_ROOT
    / "plugins/personal/skills/agent-procedures/references/procedures"
)
MIGRATIONS = {
    "write-story": "story-write-story",
    "review-story": "story-review-story",
    "plan-plot": "story-plan-plot",
    "develop-character": "story-develop-character",
}


def assert_discoverable_skill(skill: Path, *, min_description_length: int = 1) -> str:
    assert skill.is_file(), f"Missing skill entrypoint: {skill}"
    lines = skill.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].rstrip() == "---", f"Missing YAML frontmatter: {skill}"
    closing = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
    assert closing is not None, f"Unclosed YAML frontmatter: {skill}"
    frontmatter = yaml.safe_load("\n".join(lines[1:closing]))
    assert isinstance(frontmatter, dict), f"Expected a YAML mapping: {skill}"
    assert frontmatter.get("name") == skill.parent.name, skill
    description = frontmatter.get("description")
    assert isinstance(description, str) and len(description.strip()) >= min_description_length, skill

    # The native OpenCode setting takes precedence over the compatibility flag.
    metadata = frontmatter.get("metadata")
    automatic = frontmatter.get("disable-model-invocation") is not True
    if isinstance(metadata, dict):
        automatic = metadata.get("opencode/autoinvoke", automatic)
    assert automatic is True, f"Skill is not eligible for autoinvoke: {skill}"
    return "\n".join(lines[closing + 1:])


def test_migrated_commands_have_skill_files_and_matching_metadata() -> None:
    for old_name, skill_name in MIGRATIONS.items():
        assert not (COLLECTION / "commands" / f"{old_name}.md").exists()
        assert_discoverable_skill(SKILLS / skill_name / "SKILL.md", min_description_length=30)


def assert_local_markdown_links_resolve(source: Path, body: str) -> None:
    markdown = MarkdownIt()
    tokens = markdown.parse(body)
    for token in tokens:
        for child in token.children or ():
            if child.type != "link_open":
                continue
            href = child.attrGet("href") or ""
            target = urlsplit(href)
            path = unquote(target.path)
            if target.scheme or target.netloc or path.startswith("/"):
                continue
            if path and not path.endswith(".md"):
                continue
            destination = source.parent / path if path else source
            assert destination.is_file(), f"{source}: missing linked file {href}"
            if target.fragment:
                destination_tokens = markdown.parse(destination.read_text(encoding="utf-8")) if path else tokens
                # Only the simple heading IDs used in these handoffs, not a general slugger.
                headings = {
                    "-".join(inline.content.casefold().split())
                    for opening, inline in zip(destination_tokens, destination_tokens[1:])
                    if opening.type == "heading_open" and inline.type == "inline"
                }
                assert unquote(target.fragment) in headings, f"{source}: missing linked heading {href}"


@pytest.mark.parametrize("skill_name", [
    "writing-develop",
    "writing-nonfiction",
    "writing-review",
    "writing-compound",
])
def test_nonfiction_skill_is_discoverable_and_local_markdown_links_resolve(skill_name: str) -> None:
    skill = SKILLS / skill_name / "SKILL.md"
    assert_local_markdown_links_resolve(skill, assert_discoverable_skill(skill))


def test_shared_nonfiction_guidance_local_markdown_links_resolve() -> None:
    guidance = COLLECTION / "utils" / "nonfiction.md"
    assert_local_markdown_links_resolve(guidance, guidance.read_text(encoding="utf-8"))


def test_story_reference_paths_resolve_from_their_skills() -> None:
    for skill_name, relative_path in (
        ("story-plan-plot", "../story-engine-reference/story/theory/theory-narrative-structure.md"),
        ("story-develop-character", "../story-engine-reference/story/theory/theory-character-development.md"),
        ("story-write-story", "../../utils/agent-error-pattern.md"),
    ):
        content = (SKILLS / skill_name / "SKILL.md").read_text(encoding="utf-8")
        assert relative_path in content
        assert (SKILLS / skill_name / relative_path).is_file()


def test_story_dispatch_references_have_procedure_files() -> None:
    writer = (SKILLS / "story-write-story" / "SKILL.md").read_text(encoding="utf-8")
    for procedure in (
        "story-engine-wyrd-concept-developer",
        "story-engine-wyrd-character-builder",
        "story-engine-wyrd-prose-writer",
        "story-engine-wyrd-story-reviewer",
    ):
        assert f"procedure: {procedure}" in writer
        assert (PROCEDURES / f"{procedure}.md").is_file()


def test_chapter_frontmatter_fields_match_schema() -> None:
    schema = (COLLECTION / "docs" / "story-bible-schema.md").read_text(encoding="utf-8")
    selection = (SKILLS / "story-write-story" / "sample-selection.md").read_text(encoding="utf-8")
    chapter_section = re.split(
        r"^### Chapter File Schema[ \t]*$", schema, maxsplit=1, flags=re.MULTILINE
    )[1]
    chapter_section = re.split(r"^#{1,3}[ \t]+", chapter_section, maxsplit=1, flags=re.MULTILINE)[0]
    chapter_frontmatter = re.search(
        r"^```markdown[ \t]*\n---[ \t]*\n(.*?)^---[ \t]*$",
        chapter_section,
        re.MULTILINE | re.DOTALL,
    )
    assert chapter_frontmatter is not None, "Chapter File Schema must show fenced frontmatter"
    template_start = selection.index("### Selected chapter frontmatter")
    template_start = selection.index("```yaml", template_start) + len("```yaml")
    template_end = selection.index("```", template_start)
    template = selection[template_start:template_end]
    for field in (
        "chapter_number", "chapter_title", "word_count", "target_word_count",
        "generated", "quality_checked", "quality_review_status", "status",
    ):
        field_pattern = rf"^[ \t]*{field}:"
        assert re.search(field_pattern, chapter_frontmatter.group(1), re.MULTILINE)
        assert re.search(field_pattern, template, re.MULTILINE)
