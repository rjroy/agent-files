"""Black-box checks of the interactive narrative's reachable position graph."""

import json
from pathlib import Path
import re
import subprocess
import sys

import pytest


CLI = Path(__file__).resolve().parents[1] / "skills/story-interactive/scripts/narrative.py"
DEAD_END = r"\bdead[ -]end"
TRAP = r"\btraps?\b|no (?:path|route) to (?:an? )?end|cannot reach (?:an? )?end"
UNREACHABLE = r"\bunreachable\b|\bnever (?:reached|available|offered|shown|rendered)\b"
ENTRY = r"\brequires\b|\bentry\b|\barrival\b"


def offer(to: str, **rules: dict) -> dict:
    return {"text": f"Go to {to.replace('_', ' ')}.", "to": to, **rules}


def scene(text: str, choices: dict | None = None, **rules: object) -> dict:
    return {"text": text, **({"choices": choices} if choices is not None else {}), **rules}


def story(scenes: dict, **rules: dict) -> dict:
    return {"version": 1, "title": "By the Sea Wall", "start": "dock", "scenes": scenes, **rules}


def snapshot(root: Path) -> dict:
    return {
        str(path.relative_to(root)): (
            path.readlink() if path.is_symlink() else
            (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else None
        )
        for path in root.rglob("*")
    }


def check(tmp_path: Path, narrative: dict, *args: str, status: int) -> str:
    assert CLI.is_file(), f"Missing interactive narrative CLI entrypoint: {CLI}"
    cwd = tmp_path / "unrelated working directory"
    cwd.mkdir(exist_ok=True)
    source = tmp_path / "authored story.json"
    content = json.dumps(narrative, indent=2)
    if not source.exists() or source.read_text(encoding="utf-8") != content:
        source.write_text(content, encoding="utf-8")
    before = snapshot(tmp_path)
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), "check", str(source), *args],
        cwd=cwd, capture_output=True, text=True, timeout=10, check=False,
    )
    report = f"{result.stdout}\n{result.stderr}".strip()
    assert snapshot(tmp_path) == before, "check modified the narrative or created files"
    assert result.returncode == status, report
    assert not re.search(r"traceback", report, re.I), report
    return report


def finding(report: str, reason: str, *clues: str) -> None:
    """Tie identifiers and witnesses to a diagnostic without fixing its punctuation."""
    lines = report.splitlines()
    for index, line in enumerate(lines):
        if re.search(reason, line, re.I):
            context = "\n".join(lines[max(0, index - 1):index + 3])
            if all(re.search(clue, context, re.I) for clue in clues):
                return
    pytest.fail(f"Missing finding {reason!r} with context {clues!r}:\n{report}")


def assert_no_findings(report: str, *reasons: str) -> None:
    for line in report.splitlines():
        # An explicit omission or a zero count is not an issue claim.
        if re.search(
            r"\b(?:not|never) (?:assessed|checked|reported|classified)\b"
            r"|\b(?:omitted|skipped)\b"
            r"|\b(?:0|no) (?:unreachable|traps?|dead[ -]ends?)\b"
            r"|(?:unreachable|traps?|dead[ -]ends?)[^:]*:\s*0\b",
            line, re.I,
        ):
            continue
        assert not any(re.search(reason, line, re.I) for reason in reasons), report


@pytest.fixture
def lock_story() -> dict:
    return story(
        {
            "dock": scene("Two lanes reach the sea lock.", {
                "wait_tide": offer("lock", set={"tide": "falling"}),
                "take_steps": offer("lock", set={"tide": "low"}),
                "take_ridge": offer("beacon"),
            }),
            "lock": scene("The pilot watches the tide gauge.", {
                "pace_lock": offer("lock"),
            }, requires={"tide": ["low", "falling"]}),
            "harbor": scene("The pilot stamps your pass.", end=True,
                            requires={"permit": True, "tide": ["low", "falling"]}),
            "beacon": scene("You spend the night by the beacon.", end=True),
        },
        state={"tide": ["high", "falling", "low"], "permit": [False, True]},
        storylets={
            "hail_pilot": {
                **offer("harbor", when={"tide": ["low", "falling"], "permit": False},
                        set={"permit": True}),
                "at": ["lock"],
            },
        },
    )


def test_check_counts_positions_and_reports_deterministic_ending_routes_at_exact_limit(
    tmp_path: Path, lock_story: dict,
) -> None:
    # dock + two lock positions + beacon + two harbor positions. Pacing revisits
    # an identical pair; it is not a trap because the storylet can still exit.
    report = check(tmp_path, lock_story, "--limit", "6", status=0)
    assert re.search(r"\b6\s+(?:reachable\s+)?positions\b|"
                     r"\b(?:reachable\s+)?positions(?:\s+(?:reached|visited))?\s*[:=]\s*6\b",
                     report, re.I), report
    for ending, route in (
        ("harbor", r"\b(?:wait_tide|take_steps)\b(?:[^\w]+\bpace_lock\b)*[^\w]+\bhail_pilot\b"),
        ("beacon", r"\btake_ridge\b"),
    ):
        finding(report, rf"\b{ending}\b", route)
        assert len(re.findall(route, report)) == 1, f"Expected one witness for {ending}:\n{report}"
    assert check(tmp_path, lock_story, "--limit", "6", status=0) == report


def test_check_one_position_short_is_incomplete_without_negative_findings(
    tmp_path: Path, lock_story: dict,
) -> None:
    report = check(tmp_path, lock_story, "--limit", "5", status=3)
    assert re.search(r"\bincomplete\b|\binconclusive\b", report, re.I), report
    assert re.search(r"\blimit\b|\bbudget\b", report, re.I), report
    assert_no_findings(report, UNREACHABLE, TRAP, DEAD_END)


def test_check_reports_dead_end_hidden_by_a_successful_rejoin(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("The watchman asks for your chart.", {
                "show_chart": offer("crossing", set={"cleared": True}),
                "hide_chart": offer("crossing"),
            }),
            "crossing": scene("The far gate is shut.", {
                "open_gate": offer("haven", when={"cleared": True}),
            }),
            "haven": scene("Your lantern is answered.", end=True),
        },
        state={"cleared": [False, True]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, DEAD_END, r"\bcrossing\b", r"\bhide_chart\b")


def test_check_reports_state_specific_trap_despite_reachable_ending(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("The channel forks at the reef.", {
                "follow_buoys": offer("channel"),
                "enter_current": offer("channel", set={"adrift": True}),
            }),
            "channel": scene("The current carries you in circles.", {
                "circle_reef": offer("eddy"),
                "land_boat": offer("haven", when={"adrift": False}),
            }),
            "eddy": scene("The wake turns you back toward the channel.", {
                "ride_wake": offer("channel"),
            }),
            "haven": scene("The boat slides onto sand.", end=True),
        },
        state={"adrift": [False, True]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, TRAP, r"\b(?:channel|eddy)\b", r"\benter_current\b")
    assert_no_findings(report, DEAD_END)


def test_check_detects_unused_scene_offers_and_beat_at_live_host(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("The tide never falls before you leave.", {
                "cast_off": offer("haven"),
                "wade_out": offer("shoal", when={"tide": "low"}),
                "wait_for_ebb": offer("lit_host", set={"tide": "low"}),
            }, beats=[
                {"when": {"tide": "low"}, "text": "The lamp gutters."},
            ]),
            "lit_host": scene("A lantern marks the ladder at low tide."),
            "haven": scene("The boat slides onto sand.", end=True),
            "shoal": scene("A sandbar surfaces from the mist.", end=True),
        },
        state={"tide": ["high", "low"]},
        storylets={
            "lower_ladder": {**offer("haven", when={"tide": "low"}), "at": ["dock", "lit_host"]},
        },
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, UNREACHABLE, r"\bscene\b", r"\bshoal\b")
    finding(report, UNREACHABLE, r"\bdock\b", r"\bwade_out\b")
    finding(report, UNREACHABLE, r"\bdock\b", r"\bbeat\b|\bbeats\[|lamp gutters")
    # The ladder is live at lit_host, but that must not hide the unused offer at dock.
    ladder_findings = [
        line for line in report.splitlines()
        if re.search(UNREACHABLE, line, re.I) and re.search(r"\blower_ladder\b", line)
    ]
    assert len(ladder_findings) == 1, report
    assert re.search(r"\bdock\b", ladder_findings[0]), report
    assert not re.search(r"\blit_host\b", ladder_findings[0]), report


def test_check_diagnoses_guard_that_contradicts_source_requires(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("The pontoon floats only at higher tide.", {
                "launch": offer("haven"),
                "sift_sand": offer("haven", when={"tide": "low"}),
            }, requires={"tide": ["high", "falling"]}),
            "haven": scene("A keeper takes your line.", end=True),
        },
        state={"tide": ["high", "falling", "low"]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, r"\bcontradict\w*|\bimpossible\b|\bincompatible\b|\bunsatisfiable\b",
            r"\bsift_sand\b", r"\bdock\b", r"\brequires\b")


def test_check_reports_enabled_branch_that_fails_entry_after_effect(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("The watch inspects your papers.", {
                "stamp_pass": offer("barrier", set={"pass": "stamped"}),
                "forge_pass": offer("barrier", set={"pass": "forged"}),
            }),
            "barrier": scene("The watch raises the chain.", end=True,
                             requires={"pass": "stamped"}),
        },
        state={"pass": ["blank", "stamped", "forged"]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, ENTRY, r"\bbarrier\b", r"\bforge_pass\b")


def test_check_keeps_distinct_unmet_facts_for_same_rejoined_offer(tmp_path: Path) -> None:
    narrative = story(
        {
            "dock": scene("You gather what you can before the crossing.", {
                "find_latchkey": offer("crossing", set={"key": True}),
                "visit_registry": offer("crossing", set={"permit": True}),
                "prepare_crossing": offer("crossing", set={"permit": True, "key": True}),
            }),
            "crossing": scene("The watch asks to see your papers and latchkey.", {
                "raise_chain": offer("barrier"),
                "turn_back": offer("dock"),
            }),
            "barrier": scene("The watch lets you through.", end=True,
                             requires={"permit": True, "key": True}),
        },
        state={"permit": [False, True], "key": [False, True]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, ENTRY, r"\bbarrier\b", r"\braise_chain\b")
    for start, missing, other_start, other_fact in (
        ("find_latchkey", "permit", "visit_registry", "key"),
        ("visit_registry", "key", "find_latchkey", "permit"),
    ):
        # The common offer can be named once in a heading; these IDs distinguish
        # the two incoming routes regardless of how the failures are grouped.
        route = rf"\b{start}\b"
        fact = rf"\b{missing}\b"
        # Match either order, including a wrapped diagnostic, without borrowing
        # a fact across another witness or the competing unmet fact.
        within = rf"(?:(?!\b(?:{other_start}|{other_fact})\b)[^\n])*"
        gap = rf"{within}(?:\n{within})?"
        assert re.search(rf"{route}{gap}{fact}|{fact}{gap}{route}", report, re.I), report


def test_check_enforces_start_requires_before_any_choices(tmp_path: Path) -> None:
    narrative = story(
        {"dock": scene("The dock is closed without a pass.", end=True,
                       requires={"pass": True})},
        state={"pass": [False, True]},
    )
    report = check(tmp_path, narrative, status=1)
    finding(report, ENTRY, r"\bdock\b", r"\bstart\b|\binitial\b")


@pytest.mark.parametrize("limit", ["0", "-1", "many"], ids=["zero", "negative", "noninteger"])
def test_check_rejects_invalid_limits(tmp_path: Path, limit: str) -> None:
    narrative = story({"dock": scene("You moor safely.", end=True)})
    report = check(tmp_path, narrative, "--limit", limit, status=2)
    assert re.search(r"\blimit\b", report, re.I), report
