# Interactive narrative format

Use [story-interactive](../skills/story-interactive/SKILL.md) to draft and check a branching story in one engine-neutral YAML file. Track only distinctions that matter later. Two routes can share a scene without erasing what the player did.

## A delayed consequence

Save this as `ferry.yaml`. Both routes cross the river. Only at the far bank does the player see who heard the whistle.

```yaml
version: 1
title: Across the Fog
start: dock
state:
  whistle: [silent, sounded]
scenes:
  dock:
    text: The fog hides the far bank. Your brother promised to listen for a signal.
    choices:
      signal:
        text: Blow the whistle.
        set: {whistle: sounded}
        to: river
      slip_away:
        text: Push off quietly.
        to: river
  river:
    text: Halfway across, the oars scrape gravel.
    choices:
      row:
        text: Pull hard for shore.
        to: landing
  landing:
    text: The bow grinds into the reeds.
    beats:
      - when: {whistle: sounded}
        text: Your brother catches the rope before it hits the water.
      - when: {whistle: silent}
        text: You tie up alone in the dark.
    end: true
```

Compare `trace ferry.yaml signal row` with `trace ferry.yaml slip_away row`. The choice changes a fact, not the destination. The landing reads that fact without duplicating the crossing. See [The Last Bell](../examples/the-last-bell.yaml) for a larger example.

## File contract

Use the safe PyYAML subset. No duplicate or unknown keys, object-construction tags, aliases, merges or scripts. Quote strings that YAML might interpret as other types, including `'on'`, `'yes'`, `'no'` and timestamps. All IDs and fact names match ASCII `[a-z][a-z0-9_.-]*`. Keep IDs stable when revising dialogue or labels so saved routes remain useful.

| Top-level key | Meaning |
| --- | --- |
| `version` | Integer `1`. |
| `title` | Nonempty story title. |
| `start` | ID of the first scene. |
| `scenes` | Nonempty mapping of scene IDs to scenes. |
| `state` | Optional mapping of fact names to finite domains. Each domain is a nonempty list of distinct values of one type: string, boolean or integer. **The first value is initial.** Dots in names are literal, not nesting. |
| `storylets` | Optional mapping of reusable choice IDs to offers. |
| `notes` | Optional free-form string for author decisions, open questions and route bookmarks. Never evaluated as rules. |

### What happens on a turn

1. **Enter.** A scene's optional `requires` asserts what must already be true on arrival, including at `start`. It does **not** hide an incoming choice. Put availability conditions on that choice instead.
2. **Read.** Show the scene's required nonempty `text`. For optional `beats`, append the `text` of **every** matching `{when, text}` entry in list order.
3. **Choose or finish.** `end: true` ends the route and allows no outgoing choices or storylets. Otherwise, `choices` maps local IDs to offers. Each offer has `text` (menu label), `to` (target scene ID), optional `when` and optional `set`. A top-level storylet has the same fields plus `at`, a list of host scene IDs. Show matching storylets after matching local choices. Offer IDs must be unique at each host, even if conditions differ.
4. **Apply.** Only the chosen offer changes state. Its `set` assigns declared scalar constants simultaneously, leaving other facts unchanged. Then check the target's `requires` against the new state.

`when` and `requires` are mappings. All listed facts must match; each accepts one exact value or a list of allowed alternatives. An omitted guard is true. For example, `when: {tide: [low, falling], guard.knows_name: true}` needs both an allowed tide and a guard who knows the name.

There is no automatic clock, arithmetic, inference, hidden state or random trigger. Model time, world changes, decisions and trust with explicit finite values. Keep player knowledge separate from each character's knowledge. A secret revealed to the player doesn't automatically reach a guard.

## Preview and validation

`narrative.py` lives at `skills/story-interactive/scripts/narrative.py` relative to the Wyrd collection. Use the existing Wyrd virtual environment with Python 3.10+ and the script's PEP 723 dependency, `PyYAML==6.0.3`. All commands are read-only.

- `trace FILE [choice_id ...] [--json]` replays ordered available choice IDs from the start. It includes the initial scene and each step. JSON has `title` and `steps`; each step contains `scene`, rendered `text`, `state`, `choices` (ID to label) and boolean `end`.
- `play FILE [choice_id ...]` shows only the current scene, at the start or after replaying the supplied route. An unavailable supplied ID stops replay. At the prompt, you can retry an unavailable choice without advancing. `:quit` or EOF pauses and reports the route. Keep the IDs in `notes` to revisit it; the YAML stores the design, not a save game.
- `check FILE [--limit N]` reports the number of distinct reachable **(scene, state)** pairs and one sample route of choice IDs per ending scene reached, even if several states reach it. It checks storylet availability separately at each host and reports dead ends, traps with no path to an ending, unreachable scenes, offers and beats, impossible conditions and entry mismatches.

The default limit is 10,000 pairs. Exceeding it makes the check incomplete; unexplored material is not declared unreachable. Check exits: `0` complete and clean, `1` problems, `3` limit reached and inconclusive. Invalid CLI usage exits `2`.

A clean check means every reachable position has a way to finish, not that every player will finish or every choice feels consequential. Replay contrasting routes to judge whether the text earns each outcome. The checker can't infer facts from prose or validate game code. [Validate paths](../utils/file-validation-pattern.md) and respect the author's decisions. Previewing a route neither approves a branch nor authorizes changes to a linear manuscript, game data or runtime.
