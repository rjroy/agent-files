# OpenCode Slim agents

## Sources of truth

- [`config/oh-my-opencode-slim.json`](../config/oh-my-opencode-slim.json) owns the roster metadata: models, variants, explicit skill/MCP access, permissions, descriptions, and orchestrator routing. It is the repository source of truth; do not edit an installed duplicate.
- This directory owns prompt text. Setup links it into the global OpenCode configuration directory. On Windows, it uses a junction for this directory and installs a refreshable copy of the Slim JSON. See [`scripts/README.md`](../scripts/README.md#opencode-and-slim-setup).

## Roster

- **Orchestrator** coordinates tasks and delegates to the retained specialists.
- **Explorer** handles codebase discovery and research.
- **Oracle** handles technical reviews and senior problem-solving, including substantial or high-risk fixes.
- **Fixer** is the general technical builder for clear implementation work, from fixes to features.
- **Designer** handles UI/visual design and modeling where visual direction or design judgment matters.
- **Creator** produces direct creative work across prose, music, visual art, and modeling.
- **Craftsman** takes on difficult creative reviews and complex work needing imaginative, sustained refinement.

The technical pair shares relevant technical task skills; Creator and Craftsman share a broad creative skill set. Skills provide task methods, references, and quality checks. They do not grant permissions or change who owns a decision. The Orchestrator has parent-level skill access; specialists use explicit configured lists. Procedure task roles (read-only review, bounded writing, or bounded development) are separate from agent names. A receiving agent follows the selected procedure's contract; review remains read-only even for an agent that can write on other tasks. See the [agent-procedures index](../plugins/personal/skills/agent-procedures/references/index.md).

## Prompt files

OMO loads `<agent>.md` as a full prompt override and `<agent>_append.md` as an addition to the effective prompt. When both an inline config prompt and a full prompt file exist, the inline prompt wins; an append file is added to that effective base. This directory uses:

- `oracle.md` — Oracle's full role prompt.
- `fixer_append.md`, `designer_append.md`, `orchestrator_append.md` — focused additions to built-in prompts.
- `craftsman.md`, `creator.md` — canonical prompt bodies for these custom agents; their config entries intentionally have no duplicate inline prompt.

Prompt loading and config precedence are provided by the installed OMO plugin. Use `/reload` if OpenCode has not picked up your edits.
