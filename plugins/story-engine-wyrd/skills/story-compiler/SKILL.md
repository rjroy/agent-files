---
name: story-compiler
description: Stitch together, combine, or export approved Wyrd story chapters as one Markdown manuscript with a linked table of contents.
---

# Story Compiler

Use this skill when the user asks to compile or stitch together an existing story. Identify the story directory; ask for it if unclear. See the [story-bible schema](../../docs/story-bible-schema.md) for inputs and review states.

The compiler requires a POSIX system with `os.O_NOFOLLOW` and `os.O_NONBLOCK` and a filesystem that supports hard links. Native Windows is not supported.

Use the canonical `SKILL_DIR` supplied by the skill loader, not the working directory. Prefer the collection's `"$SKILL_DIR/../../.venv/bin/python"`; otherwise use a Python 3.10+ interpreter that already has the pinned dependencies. For setup, see the [collection README](../../README.md#compile-a-manuscript). Do not install dependencies during compilation.

```bash
COMPILER_PYTHON="$SKILL_DIR/../../.venv/bin/python"
if [ ! -x "$COMPILER_PYTHON" ]; then COMPILER_PYTHON=python3; fi
"$COMPILER_PYTHON" "$SKILL_DIR/scripts/compile_story.py" "$STORY_DIR"
```

The compiler reads `PLAN.md`, `metadata.json`, and the manuscript chapters. It prints the output path on success: `<title-kebab>-FULL.md` in the story directory. It never replaces an existing manuscript; an identical result is a successful rerun. Compilation does not certify final review.

If compilation is blocked only by missing or unready chapters, relay the reported chapter numbers and reasons. Rerun with `--allow-partial` only after the user explicitly approves omitting them. The partial document marks the gaps and omits the unready text. Report other failures as blockers; do not assemble the manuscript by hand or with an AI fallback, and do not alter source files to make compilation pass.

For an older story with part-local numbering, use only the verified `legacy_chapter_numbers` map already saved in `metadata.json`. Never infer offsets. If a map is needed or disputed, stop and refer it to the story parent; saving a verified map requires separate explicit author approval and is not part of compilation.
