"""Black-box checks for the player-facing narrative CLI."""

import json
from pathlib import Path
import re
import subprocess
import sys

import pytest


CLI = Path(__file__).resolve().parents[1] / "skills/story-interactive/scripts/narrative.py"
DOCK = "The night ferry is moored at the quay."
OFFICE = "The clerk slides the register across the desk."
LOCK = "Water rises against the lock gates."
WELCOME = "The pilot raises a lantern in greeting."
SILENCE = "The pilot turns the lantern away."
HAVEN = "You step ashore beneath warm windows."
SHOAL = "The boat grinds to a halt on the shoal."
NOTES = "Author bookmark: add a second ferry in the next draft."
FACT = "pilot.recognition"
UNSIGNED = "awaiting-ink"
SIGNED = "captain-approved"
ROUTE = ("request_stamp", "enter_lock")


@pytest.fixture
def ferry(tmp_path: Path) -> Path:
    story = {
        "version": 1,
        "title": "Lantern at the Lock",
        "start": "dock",
        "notes": NOTES,
        "state": {FACT: [UNSIGNED, SIGNED]},
        "scenes": {
            "dock": {
                "text": DOCK,
                "choices": {
                    "request_stamp": {
                        "text": "Ask the clerk to sign",
                        "to": "office",
                        "set": {FACT: SIGNED},
                    },
                    "skip_clerk": {"text": "Head straight to the lock", "to": "lock"},
                },
            },
            "office": {
                "text": OFFICE,
                "choices": {"enter_lock": {"text": "Go down to the lock", "to": "lock"}},
            },
            "lock": {
                "text": LOCK,
                "beats": [
                    {"text": WELCOME, "when": {FACT: SIGNED}},
                    {"text": SILENCE, "when": {FACT: UNSIGNED}},
                ],
                "choices": {
                    "walk_bank": {"text": "Follow the towpath", "to": "haven"},
                    "take_rope": {
                        "text": "Uncoil the rope",
                        "to": "shoal",
                        "when": {FACT: UNSIGNED},
                    },
                },
            },
            "haven": {"text": HAVEN, "end": True},
            "shoal": {"text": SHOAL, "end": True},
        },
        "storylets": {
            "hail_pilot": {
                "at": ["lock"],
                "text": "Ask the pilot for passage",
                "to": "haven",
                "when": {FACT: SIGNED},
            },
        },
    }
    source = tmp_path / "authored ferry.json"
    source.write_text(json.dumps(story, indent=2), encoding="utf-8")
    return source


def play(source: Path, *route: str, typed: str = "") -> subprocess.CompletedProcess[str]:
    assert CLI.is_file(), f"Missing interactive narrative CLI entrypoint: {CLI}"
    cwd = source.parent / "unrelated working directory"
    cwd.mkdir()
    before = source.read_bytes(), source.stat().st_mtime_ns
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), "play", str(source), *route],
        cwd=cwd, input=typed, capture_output=True, text=True, timeout=10, check=False,
    )
    assert set(source.parent.rglob("*")) == {source, cwd}, "play created or removed files"
    assert (source.read_bytes(), source.stat().st_mtime_ns) == before, "play modified its input"
    assert not re.search(r"\btraceback\b", output(result), re.I), output(result)
    return result


def output(result: subprocess.CompletedProcess[str]) -> str:
    return f"{result.stdout}\n{result.stderr}"


def assert_private_details_hidden(result: subprocess.CompletedProcess[str]) -> None:
    report = output(result)
    for detail in (NOTES, FACT, SIGNED, UNSIGNED):
        assert detail not in report, f"Leaked author detail {detail!r}:\n{report}"


@pytest.mark.parametrize("pause", ["", ":quit\nhail_pilot\n"], ids=["eof", "quit"])
def test_play_pauses_and_reports_ordered_replay_ids(ferry: Path, pause: str) -> None:
    result = play(ferry, typed="\n".join(ROUTE) + "\n" + pause)
    assert result.returncode == 0, output(result)
    for clue in (DOCK, OFFICE, LOCK, "request_stamp", "Ask the clerk to sign",
                 "enter_lock", "Go down to the lock"):
        assert clue in result.stdout, result.stdout
    assert result.stdout.index(DOCK) < result.stdout.index(OFFICE) < result.stdout.index(LOCK)
    # Unlike menu items, the reported route has the IDs together without labels.
    assert re.search(r"\brequest_stamp\b[\s,;:>\-\[\]'\"`→]+\benter_lock\b",
                     output(result)), output(result)
    assert HAVEN not in output(result), output(result)
    assert_private_details_hidden(result)


def test_play_resumes_with_only_current_prose_and_available_offers(ferry: Path) -> None:
    result = play(ferry, *ROUTE)
    assert result.returncode == 0, output(result)
    for clue in (LOCK, WELCOME, "walk_bank", "Follow the towpath",
                 "hail_pilot", "Ask the pilot for passage"):
        assert clue in result.stdout, result.stdout
    for hidden in (DOCK, OFFICE, "Ask the clerk to sign", "Go down to the lock",
                   SILENCE, "take_rope", "Uncoil the rope", HAVEN, SHOAL):
        assert hidden not in output(result), output(result)
    assert_private_details_hidden(result)


def test_play_rejects_unavailable_typed_choice_then_finishes(ferry: Path) -> None:
    result = play(ferry, *ROUTE, typed="take_rope\nhail_pilot\nnever_read_me\n")
    report = output(result)
    assert result.returncode == 0, report
    assert re.search(
        r"invalid|unknown|unavailable|not (?:an? )?(?:available|listed|valid|recognized)"
        r"|try again|choose a listed",
        report, re.I,
    ), report
    assert LOCK in result.stdout and HAVEN in result.stdout, result.stdout
    assert result.stdout.index(LOCK) < result.stdout.index(HAVEN)
    for unexpected in (SHOAL, "Uncoil the rope", "never_read_me"):
        assert unexpected not in report, report
    assert not re.search(r"\bpaused\b", report, re.I), report
    assert_private_details_hidden(result)


@pytest.mark.parametrize("stale_id", ["take_rope", "removed_route"], ids=["gated", "unknown"])
def test_play_rejects_stale_startup_route_without_restarting(ferry: Path, stale_id: str) -> None:
    result = play(ferry, *ROUTE, stale_id, typed="request_stamp\nenter_lock\nhail_pilot\n")
    report = output(result)
    assert result.returncode > 0, report
    assert stale_id in report, report
    for prose in (DOCK, OFFICE, LOCK, HAVEN, SHOAL):
        assert prose not in report, report


def break_towpath_arrival(ferry: Path, *, keep_pilot: bool) -> None:
    story = json.loads(ferry.read_text(encoding="utf-8"))
    scenes = story["scenes"]
    # On ROUTE the pass is signed. Walking the bank invalidates it, so the
    # visible choice fails only after its effect is applied to the trial state.
    scenes["lock"]["choices"]["walk_bank"].update(to="shoal", set={FACT: UNSIGNED})
    scenes["shoal"]["requires"] = {FACT: SIGNED}
    if not keep_pilot:
        del story["storylets"]
    ferry.write_text(json.dumps(story, indent=2), encoding="utf-8")


def test_play_reports_dead_end_when_visible_choices_all_fail_arrival(ferry: Path) -> None:
    break_towpath_arrival(ferry, keep_pilot=False)
    result = play(ferry, *ROUTE, typed="")
    report = output(result)
    assert result.returncode == 1, report
    assert re.search(
        r"\bdead[ -]end\b|\bno (?:valid|legal|playable)(?: outgoing)? "
        r"(?:choices?|offers?|transitions?|moves?|exits?)\b",
        report, re.I,
    ), report
    assert not re.search(r"\bpaused\b", report, re.I), report
    assert HAVEN not in report and SHOAL not in report, report


def test_play_keeps_visible_choice_and_recovers_from_failed_arrival(ferry: Path) -> None:
    break_towpath_arrival(ferry, keep_pilot=True)
    result = play(ferry, *ROUTE, typed="walk_bank\nhail_pilot\n")
    report = output(result)
    assert result.returncode == 0, report
    assert re.search(
        r"\b(?:requires|entry|arrival|cannot|unavailable|invalid|blocked)\b|can't|could not",
        report, re.I,
    ), report
    before_ending, ending, _ = result.stdout.partition(HAVEN)
    assert ending, report
    for clue in ("walk_bank", "Follow the towpath", "hail_pilot", "Ask the pilot for passage"):
        assert clue in before_ending, result.stdout
    # Hailing the pilot after the failed attempt still needs the signed pass.
    assert SHOAL not in report, report
    assert not re.search(r"\bpaused\b", report, re.I), report
