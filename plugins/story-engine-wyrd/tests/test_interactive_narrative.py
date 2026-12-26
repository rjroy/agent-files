"""Behavioral checks for the interactive narrative CLI using authored fixtures."""

import json
from pathlib import Path
import re
import subprocess
import sys
from textwrap import dedent

import pytest


CLI = Path(__file__).resolve().parents[1] / "skills/story-interactive/scripts/narrative.py"
TITLE = "The Borrowed Tide"
QUAY = "The ferryman folds a chart as you approach."
GATE = "A brass sluice gate blocks the channel."
MARK = "You recognize the keeper's mark."
OATH = "The ferryman's oath gives you standing here."
LIGHT = "There is still enough light to read the lock."
VAULT = "The tide ledger lies open."
HOME = "You take the last ferry home."
NOTES = 'notes: "The king may intervene in a future draft; for now he is not a route."'

HARBOR = f"""\
version: 1
title: {TITLE}
start: quay
{NOTES}
state:
  keeper.secret: [false, true]
  trust: [wary, sworn]
  bells: [0, 1, 2]
scenes:
  quay:
    text: {QUAY}
    choices:
      study: {{text: Read the chart, to: gate, set: {{keeper.secret: true}}}}
      pledge: {{text: Give your word, to: gate, set: {{trust: sworn}}}}
      wait: {{text: Wait for the bell, to: gate, set: {{bells: 1}}}}
  gate:
    text: {GATE}
    beats:
      - {{when: {{keeper.secret: true}}, text: "{MARK}"}}
      - {{when: {{trust: sworn}}, text: "{OATH}"}}
      - {{when: {{bells: [0, 1]}}, text: "{LIGHT}"}}
    choices:
      leave: {{text: Catch the ferry, to: home}}
      petition:
        text: Ask the keeper for passage
        to: home
        when: {{keeper.secret: false, trust: sworn}}
      signal:
        text: Signal under cover of the bell
        to: home
        when: {{bells: [1, 2]}}
  vault:
    text: {VAULT}
    requires: {{keeper.secret: true, trust: sworn, bells: 2}}
    end: true
  home: {{text: "{HOME}", end: true}}
storylets:
  bargain:
    at: [quay, gate]
    text: Trade the secret for passage
    when: {{keeper.secret: true, trust: wary}}
    set: {{trust: sworn, bells: 2}}
    to: vault
"""


@pytest.fixture
def harbor(tmp_path: Path) -> Path:
    return write_narrative(tmp_path, HARBOR)


def write_narrative(root: Path, source: str) -> Path:
    path = root / "authored story.yaml"
    path.write_text(dedent(source), encoding="utf-8")
    return path


def snapshot(root: Path) -> dict[str, bytes | Path | None]:
    contents: dict[str, bytes | Path | None] = {}
    for path in root.rglob("*"):
        name = str(path.relative_to(root))
        if path.is_symlink():
            contents[name] = path.readlink()
        else:
            contents[name] = path.read_bytes() if path.is_file() else None
    return contents


def run_narrative(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    assert CLI.is_file(), f"Missing interactive narrative CLI entrypoint: {CLI}"
    cwd = root / "unrelated working directory"
    cwd.mkdir(exist_ok=True)
    before = snapshot(root)
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert snapshot(root) == before, "Narrative CLI modified its input or left output files"
    return result


def diagnostics(result: subprocess.CompletedProcess[str]) -> str:
    return f"{result.stdout}\n{result.stderr}".strip()


def trace_json(path: Path, *route: str) -> dict:
    result = run_narrative(path.parent, "trace", str(path), *route, "--json")
    assert result.returncode == 0, diagnostics(result)
    return json.loads(result.stdout)


def assert_trace_refused(path: Path, *route: str, diagnostic: tuple[str, ...]) -> None:
    # Both modes must buffer a failed replay rather than dumping its valid prefix.
    for flags in ((), ("--json",)):
        result = run_narrative(path.parent, "trace", str(path), *route, *flags)
        message = diagnostics(result)
        assert result.returncode > 0, f"Expected a clean refusal: {message}"
        assert not re.search(r"traceback|fatal python error", message, re.I), message
        for clue in diagnostic:
            assert re.search(clue, message, re.I), f"Expected {clue!r} in diagnostic: {message}"
        for prose in (QUAY, GATE, MARK, OATH, LIGHT, VAULT, HOME):
            assert prose not in message, f"Prose leaked from a failed trace: {message}"


def step(
    scene: str,
    text: str,
    choices: dict[str, str],
    *,
    secret: bool = False,
    trust: str = "wary",
    bells: int = 0,
    end: bool = False,
) -> dict:
    return {
        "scene": scene,
        "text": text,
        "state": {"keeper.secret": secret, "trust": trust, "bells": bells},
        "choices": choices,
        "end": end,
    }


def opening_step() -> dict:
    return step("quay", QUAY, {
        "study": "Read the chart",
        "pledge": "Give your word",
        "wait": "Wait for the bell",
    })


def test_narrative_entrypoint_advertises_trace(tmp_path: Path) -> None:
    result = run_narrative(tmp_path, "--help")
    assert result.returncode == 0, diagnostics(result)
    assert re.search(r"\btrace\b", result.stdout), result.stdout
    trace_help = run_narrative(tmp_path, "trace", "--help")
    assert trace_help.returncode == 0, diagnostics(trace_help)
    assert "--json" in trace_help.stdout


def test_trace_initial_step_and_gated_storylet_to_terminal(harbor: Path) -> None:
    assert trace_json(harbor) == {"title": TITLE, "steps": [opening_step()]}

    replay = trace_json(harbor, "study", "bargain")
    passage = {"leave": "Catch the ferry", "bargain": "Trade the secret for passage"}
    assert replay == {
        "title": TITLE,
        "steps": [
            opening_step(),
            step("gate", f"{GATE}\n\n{MARK}\n\n{LIGHT}", passage, secret=True),
            step("vault", VAULT, {}, secret=True, trust="sworn", bells=2, end=True),
        ],
    }
    assert list(replay["steps"][1]["choices"]) == ["leave", "bargain"]
    # Python's dict equality alone would accept the wrong JSON numeric/boolean types.
    for item in replay["steps"]:
        assert type(item["state"]["keeper.secret"]) is bool
        assert type(item["state"]["bells"]) is int
        assert type(item["end"]) is bool


def test_rejoined_scene_reads_route_specific_trust_and_time(harbor: Path) -> None:
    leave = {"leave": "Catch the ferry"}
    assert trace_json(harbor, "pledge", "petition") == {
        "title": TITLE,
        "steps": [
            opening_step(),
            step("gate", f"{GATE}\n\n{OATH}\n\n{LIGHT}", {
                **leave, "petition": "Ask the keeper for passage",
            }, trust="sworn"),
            step("home", HOME, {}, trust="sworn", end=True),
        ],
    }
    assert trace_json(harbor, "wait", "signal") == {
        "title": TITLE,
        "steps": [
            opening_step(),
            step("gate", f"{GATE}\n\n{LIGHT}", {
                **leave, "signal": "Signal under cover of the bell",
            }, bells=1),
            step("home", HOME, {}, bells=1, end=True),
        ],
    }


def test_storylet_is_offered_at_each_host_when_its_guard_matches(tmp_path: Path) -> None:
    path = write_narrative(tmp_path, HARBOR.replace("[false, true]", "[true, false]"))
    initial, arrival = trace_json(path, "bargain")["steps"]
    assert initial["scene"] == "quay"
    assert initial["state"]["keeper.secret"] is True
    assert list(initial["choices"]) == ["study", "pledge", "wait", "bargain"]
    assert arrival == step("vault", VAULT, {}, secret=True, trust="sworn", bells=2, end=True)


def test_default_trace_shows_current_scene_options_state_and_route(harbor: Path) -> None:
    result = run_narrative(harbor.parent, "trace", str(harbor), "study")
    assert result.returncode == 0, diagnostics(result)
    for clue in ("gate", GATE, "leave", "Catch the ferry", "bargain",
                 "Trade the secret for passage", "keeper.secret", "true", "study"):
        assert clue.casefold() in result.stdout.casefold(), result.stdout


def test_trace_allows_unfinished_scene_without_state_or_offers(tmp_path: Path) -> None:
    path = write_narrative(tmp_path, """\
        version: 1
        title: Low Water
        start: pier
        scenes:
          pier:
            text: The pier is empty.
        """)
    assert trace_json(path) == {
        "title": "Low Water",
        "steps": [
            {"scene": "pier", "text": "The pier is empty.", "state": {}, "choices": {}, "end": False},
        ],
    }


@pytest.mark.parametrize(
    "route, clue",
    [
        pytest.param(("study", "invented"), "invented", id="unknown-choice"),
        pytest.param(("wait", "bargain"), "bargain", id="gated-storylet"),
        pytest.param(("wait", "petition"), "petition", id="gated-local-choice"),
        pytest.param(("study", "bargain", "leave"), "leave", id="past-terminal"),
    ],
)
def test_trace_refuses_unavailable_route_ids(harbor: Path, route: tuple[str, ...], clue: str) -> None:
    assert_trace_refused(harbor, *route, diagnostic=(clue,))


def test_trace_refuses_arrival_that_fails_entry_assertion(tmp_path: Path) -> None:
    path = write_narrative(tmp_path, HARBOR.replace(
        "set: {trust: sworn, bells: 2}", "set: {trust: sworn, bells: 1}",
    ))
    assert_trace_refused(path, "study", "bargain", diagnostic=("vault", "requires|bells"))


def test_trace_checks_entry_assertion_at_initial_scene(tmp_path: Path) -> None:
    path = write_narrative(tmp_path, HARBOR.replace(
        "  quay:\n", "  quay:\n    requires: {keeper.secret: true}\n",
    ))
    assert_trace_refused(path, diagnostic=("quay", "requires|keeper.secret"))


def test_trace_rejects_empty_scene_map(tmp_path: Path) -> None:
    header = HARBOR.split("scenes:\n", 1)[0]
    path = write_narrative(tmp_path, f"{header}scenes: {{}}\n")
    assert_trace_refused(path, diagnostic=("scenes",))


@pytest.mark.parametrize(
    "original, replacement, clue",
    [
        pytest.param("version: 1", "version: true", "version", id="boolean-version"),
        pytest.param(f"title: {TITLE}", 'title: ""', "title", id="blank-title"),
        pytest.param("start: quay", "start: missing", "start|missing", id="unknown-start"),
        pytest.param("notes: ", "marginalia: ", "marginalia|notes", id="unknown-field"),
        pytest.param(NOTES, "notes: [draft]", "notes", id="malformed-notes"),
        pytest.param("state:\n", "state:\n  éclair: [false]\n", "éclair|state|fact",
                     id="non-ascii-id"),
        pytest.param("bells: [0, 1, 2]", "bells: [0, true]", "bells", id="mixed-domain"),
        pytest.param("bells: [0, 1, 2]", "bells: [0, 1, 1]", "bells", id="duplicate-domain"),
        pytest.param("bells: [0, 1, 2]", "bells: []", "bells", id="empty-domain"),
        pytest.param("trust: [wary, sworn]", 'trust: [wary, sworn, ""]', "trust",
                     id="empty-string-domain-member"),
        pytest.param("when: {bells: [1, 2]}", "when: {bells: [1, 9]}", "signal|bells|when",
                     id="guard-outside-domain"),
        pytest.param("when: {bells: [1, 2]}", "when: {bells: []}", "signal|bells|when",
                     id="empty-guard-alternatives"),
        pytest.param("when: {keeper.secret: false, trust: sworn}",
                     "when: {keeper.secret: 0, trust: sworn}", "petition|keeper.secret|when",
                     id="boolean-guard-is-not-int"),
        pytest.param("set: {bells: 1}", "set: {bells: true}", "wait|bells|set",
                     id="integer-effect-is-not-bool"),
        pytest.param("set: {bells: 1}", "set: {rumor: 1}", "wait|rumor|set",
                     id="undeclared-effect-fact"),
        pytest.param("to: home\n        when: {bells", "to: nowhere\n        when: {bells",
                     "signal|nowhere", id="broken-target-off-path"),
        pytest.param("to: vault", "to: vault\n    to: home", r"bargain|duplicate|\bto\b",
                     id="duplicate-nested-key"),
        pytest.param("at: [quay, gate]", "at: quay", "bargain|\\bat\\b", id="malformed-hosts"),
        pytest.param("at: [quay, gate]", "at: [quay, missing]", "bargain|missing",
                     id="unknown-storylet-host"),
        pytest.param("  bargain:\n", "  leave:\n", "leave|gate", id="storylet-local-collision"),
        pytest.param("at: [quay, gate]", "at: [quay, gate, home]", "home|bargain",
                     id="terminal-storylet"),
        pytest.param("  gate:\n", "  gate:\n    end: true\n", "gate|end", id="terminal-local-choice"),
        pytest.param(f"text: {VAULT}", "text: [ledger]", "vault|text", id="malformed-scene-text"),
    ],
)
def test_trace_validates_entire_document_before_replaying(
    tmp_path: Path, original: str, replacement: str, clue: str,
) -> None:
    assert HARBOR.count(original) == 1
    path = write_narrative(tmp_path, HARBOR.replace(original, replacement))
    assert_trace_refused(path, "study", diagnostic=(clue,))


def test_trace_rejects_unsafe_yaml_tags(tmp_path: Path) -> None:
    # If evaluated by an unsafe loader, this would yield a schema-valid notes string.
    tag = '!!python/object/apply:builtins.str ["Draft note"]'
    path = write_narrative(tmp_path, HARBOR.replace(NOTES, f"notes: {tag}"))
    assert_trace_refused(path, diagnostic=(r"yaml|tag|constructor|notes",))


def test_trace_rejects_out_of_range_yaml_unicode_escape(tmp_path: Path) -> None:
    path = write_narrative(tmp_path, HARBOR.replace(NOTES, r'notes: "\U00110000"'))
    assert_trace_refused(path, diagnostic=(r"yaml|unicode|notes",))
