# Story Engine of Wyrd

<img src="assets/logo.svg" width="120" align="right" />

Wyrd helps you [write nonfiction](#write-nonfiction), [develop a fiction manuscript](skills/story-write-story/SKILL.md), [build a playable branching story](skills/story-interactive/SKILL.md) or workshop a single scene.

## Write nonfiction

Start anywhere in an essay, article, newsletter, explainer, opinion piece or personal narrative. Bring a question, notes or a paragraph that doesn't sound like you. Work in chat without setting up a persona, research file or manuscript approval sequence.

- **Find the angle** with [writing-develop](skills/writing-develop/SKILL.md): “Interview me about our library's late hours. What would a parent want to know before deciding whether to go?”
- **Jump straight to prose** with [writing-nonfiction](skills/writing-nonfiction/SKILL.md): “Just draft the newsletter. We're open until eight on Thursdays. Keep my line: ‘You can come after dinner.’”
- **Get a read-only critique** with [writing-review](skills/writing-review/SKILL.md): “Where does my argument outrun the evidence? Where do I start sounding like a press release?”

Move between requests without repeating settled choices. Research can fill evidence gaps as needed. Wyrd shouldn't invent facts, findings, quotes or first-person experiences and beliefs. For a judgment call, ask explicitly: “Bring in Virelan to weigh whether we should lead with the turnout figures.” You decide: “Lead with the hours. Revise only the opening.”

Feedback on this piece stays in the conversation. To reuse it, try [writing-compound](skills/writing-compound/SKILL.md): “For family newsletters, use everyday language and give the visit details first. Show me what you'd save.” Separating voice, editorial standards and audience takes inspiration from [Every's Compound Writing](https://every.to/guides/compound-writing). Saving guidance requires separate, explicit approval of the exact change and destination, `.writing-state/author-guidance.md`, apart from fiction's `.story-state/`.

## Start a story

Ask in ordinary language. Give the premise, constraints and stopping point you already have.

- **Start a story:** “Write a short mystery about a ferryman who takes names as payment. Show me the concept before planning.”
- **Model a quest:** “Let me play both routes to the hearing. If I told the ferryman my real name, have him remember it when he testifies.”
- **Work on a plot:** “The reader learns the ferryman's secret too soon. Help me move the reveal without changing the ending.”
- **Develop a character:** “Give the ferryman a reason to refuse a fare. Show how he'd say no to his daughter.”
- **Resume:** “Continue `.story-state/the-last-crossing/`. Show me the chapter choices I left open.”

Use [story-plan-plot](skills/story-plan-plot/SKILL.md) or [story-develop-character](skills/story-develop-character/SKILL.md) for a standalone workshop. They can save an outline or profile with your approval, but don't start a story or change its canon. Choose [story-write-story](skills/story-write-story/SKILL.md) when you want saved decisions, chapter drafts and review across sessions.

Bring your own setting or draw on the [story-engine-reference](skills/story-engine-reference/SKILL.md) library. Its worlds, genre lenses, formats and craft notes are optional resources. For example, ask for a mystery in Hope's Reach or use the mystery lens in your own world.

Suppose you've worked out that the ferry takes names as payment and the ferryman's daughter needs to cross in disguise. Say “Let's write the story from her point of view” or “Let me play her as she steps aboard.” Either way, you can interrupt: “Wait, he'd know her voice. Let's work out how she pays without speaking, then go back to the deck.”

You don't need to call each skill or repeat settled choices in the conversation. Starting from scratch? “Make an interactive narrative” gets you a provisional opening you can play right away. Even “just improvise” leaves manuscript approvals and permission to save a design with you.

## Writing for games

Try “If the player spares the ferryman, what changes when they return?” for quest planning, “Give him a nervous bark when the guards pass” for character voice, or “Write the cutscene and the note he leaves behind” for text in chat. Ask about existing lore, or supply both routes and ask, “Where does he know something the player only told him on the other path?”

Standalone requests don't start a manuscript or edit game data. Game mechanics, balance, UI implementation and ordinary correspondence fall outside Wyrd. The compiler is for story chapters only.

## Try a branching story

For possible outcomes, brainstorm in chat. To play through consequences, [story-interactive](skills/story-interactive/SKILL.md) tracks how choices change later scenes, including what each character knows. Start inline. Save or revise a [YAML design](docs/interactive-narrative.md) only with your approval. This is an authoring preview, not a game runtime.

From `plugins/story-engine-wyrd/`, skip setup if you have the compiler environment (Python 3.10+ and PyYAML 6.0.3). Otherwise, with a recent `uv`:

```sh
test -e .venv || uv venv .venv
uv pip install --python .venv/bin/python -r skills/story-interactive/scripts/narrative.py
```

Check and play [The Last Bell](examples/the-last-bell.yaml), then compare two arrivals at the same landing:

```sh
.venv/bin/python skills/story-interactive/scripts/narrative.py check examples/the-last-bell.yaml
.venv/bin/python skills/story-interactive/scripts/narrative.py play examples/the-last-bell.yaml
.venv/bin/python skills/story-interactive/scripts/narrative.py trace examples/the-last-bell.yaml help_inez check_the_runner keep_moving
.venv/bin/python skills/story-interactive/scripts/narrative.py trace examples/the-last-bell.yaml help_inez check_the_runner show_inez
```

In `play`, enter choice IDs. Type `:quit` to see your route. Append those IDs in order after the filename in `play` to replay your choices and continue. `check` explores up to 10,000 scene–state pairs by default (`--limit N`); exceeding the limit means the check is incomplete. A clean check tests route logic, not narrative quality or author approval.

## Fiction manuscript approvals and review

1. **Concept, plan and characters.** Approve the concept, then review and approve the expanded plan. Approve each proposed character profile separately. Even a sole proposal needs your decision.
2. **Chapter drafts.** One finished draft goes to review by default. Ask for alternatives when the difference is worth reading in full: “Show this chapter from the ferryman's perspective and from his daughter's.” You choose unless you explicitly delegate that choice. In that case the writing skill reads the finished versions and explains the tradeoff. For a quicker comparison, ask to discuss the approaches without drafting both.
3. **Review findings.** Each selected chapter gets a quality review. Continuity checks run every three chapters. A blocking finding pauses progress for revision, your own edits or explicit acceptance. `accepted_with_issues` preserves the finding; it isn't a pass. Changed text needs fresh review.

The writing skill coordinates decisions, saves selected text and records outcomes. `creator` produces only the assigned proposals, drafts or planning files. Each review uses a fresh, read-only `craftsman` and explains the evidence and its effect on the story. Final review covers the manuscript in batches, passing notes forward between independent reviews. The last chapter alone doesn't mark the story complete.

## Ask for a separate read

[story-review-story](skills/story-review-story/SKILL.md) checks continuity across completed chapters on demand. For example: “Check `.story-state/the-last-crossing/` for who knows the ferryman's name and when.”

For a different question, explicitly request a **manuscript-only first read**: “Where did you first suspect the daughter, and what tipped you off?” A separate reader sees the prose and reader-facing headings without the plan, conversation or prior findings. This reveals what comes through on the page, but can't check the text against your intentions. Both reads are informational: they don't edit files, block progress or replace scheduled reviews.

## Find and resume a manuscript

Give the story directory, even before planning, or the path to its `PLAN.md`. Files appear as work progresses:

```text
.story-state/the-last-crossing/
  metadata.json
  concept-approved.md
  PLAN.md
  characters/
  chapters/chapter-01.md
  world-state/
  plot-threads/
  quality-rubrics.md
  final-review-notes.md
```

Stories with parts use `chapters/part-N/chapter-NN.md` and keep numbering across parts. Pending choices stay in sample files at the story root. Resume checks the saved decisions, actual text and review records for the earliest unfinished step. Older choices and approved work stay in place; old scores and probabilities have no effect on selection. See the [story bible schema](docs/story-bible-schema.md) for file formats and review states.

If an older story restarts numbering in each part, keep the files in place. You can approve a [verified chapter mapping](docs/story-bible-schema.md#part-local-chapter-numbers) for compilation.

### Optional Author Guidance

Try: “For future mysteries, put a fair clue in view before the first accusation; it makes the reveal feel earned. Show me what you'd save.” Approve the proposed Markdown edit to save scoped guidance in `.story-state/author-guidance.md` in this workspace. Keep one-story reasons in that story's optional `editorial-notes.md` instead. Ask to inspect, narrow, or retire an entry at any time.

Writing, resuming, plot planning, and character development can reuse applicable guidance without changing canon, selections, or reviews. The engine checks whether it helped at the next natural feedback point. Choosing or accepting a draft never saves a preference.

[story-compound](skills/story-compound/SKILL.md) requires your explicit approval of the exact change and destination before any guidance is saved, updated or removed.

## Compile a manuscript

Compilation is separate from writing and review. From `plugins/story-engine-wyrd/`, use a recent `uv` and Python 3.10+ to install PyYAML and markdown-it-py from the script's PEP 723 metadata:

```sh
test -e .venv || uv venv .venv
uv pip install --python .venv/bin/python -r skills/story-compiler/scripts/compile_story.py
```

Replace `STORY_DIR` with your story directory. The compiler installs nothing at runtime.

```sh
.venv/bin/python skills/story-compiler/scripts/compile_story.py STORY_DIR
```

The compiler requires a POSIX system with `os.O_NOFOLLOW` and `os.O_NONBLOCK` and a filesystem that supports hard links for safe publication. Native Windows is not supported. See [story-compiler](skills/story-compiler/SKILL.md) for output details. Use `--allow-partial` only with explicit author approval to compile despite identified gaps. Never silently replace an existing output.

## Tests

After setup, install pytest only if needed for testing:

```sh
uv pip install --python .venv/bin/python pytest
.venv/bin/python -m pytest tests/
```

## License

MIT

## Author

Ronald Roy (gsdwig@gmail.com)
