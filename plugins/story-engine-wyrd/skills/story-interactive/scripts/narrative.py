# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML==6.0.3"]
# ///
"""Check, trace, or play a Wyrd interactive narrative."""

import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import stat
import sys
from typing import TypedDict

try:
    import yaml
except ImportError:
    yaml = None


ID = re.compile(r"[a-z][a-z0-9_.-]*")
DEFAULT_LIMIT = 10_000
Scalar = str | bool | int
State = dict[str, Scalar]
Condition = dict[str, tuple[Scalar, ...]]


class NarrativeError(Exception):
    """The story or requested route cannot be used."""


class EntryError(NarrativeError):
    """A scene's arrival assertion failed."""

    def __init__(self, scene_id: str, unmet_facts: tuple[str, ...], *, context: str = ""):
        self.unmet_facts = unmet_facts
        super().__init__(f"{context}scene '{scene_id}' requires unmet facts: {', '.join(unmet_facts)}")


def yaml_error(mark, message: str) -> NarrativeError:
    return NarrativeError(f"YAML line {mark.line + 1}, column {mark.column + 1}: {message}")


def load_yaml(source: str) -> object:
    if yaml is None:
        raise NarrativeError("PyYAML==6.0.3 is needed; use the Wyrd virtual environment")

    prefix = "tag:yaml.org,2002:"
    allowed_tags = {prefix + name for name in ("map", "seq", "str", "int", "bool", "null")}

    class NarrativeLoader(yaml.SafeLoader):
        def compose_node(self, parent, index):
            if self.check_event(yaml.AliasEvent):
                raise yaml_error(self.peek_event().start_mark, "aliases are not allowed")
            node = super().compose_node(parent, index)
            if node.tag == prefix + "merge":
                raise yaml_error(node.start_mark, "merge keys are not allowed")
            if node.tag not in allowed_tags:
                raise yaml_error(node.start_mark, "unsupported tag or value type; quote literal strings")
            if isinstance(node, yaml.ScalarNode):
                try:
                    node.value.encode("utf-8")
                except UnicodeEncodeError:
                    raise yaml_error(node.start_mark, "invalid Unicode in scalar") from None
            return node

        def construct_mapping(self, node, deep=False):
            if not isinstance(node, yaml.MappingNode):
                raise yaml_error(node.start_mark, "expected a mapping")
            result = {}
            for key_node, value_node in node.value:
                if not isinstance(key_node, yaml.ScalarNode) or key_node.tag != prefix + "str":
                    raise yaml_error(key_node.start_mark, "mapping keys must be strings")
                key = key_node.value
                if key in result:
                    label = f" '{key}'" if ID.fullmatch(key) else ""
                    raise yaml_error(key_node.start_mark, f"duplicate mapping key{label}")
                result[key] = self.construct_object(value_node, deep=deep)
            return result

        def construct_object(self, node, deep=False):
            try:
                return super().construct_object(node, deep=deep)
            except (ValueError, KeyError, IndexError):
                raise yaml_error(node.start_mark, "malformed scalar value") from None

    try:
        return yaml.load(source, Loader=NarrativeLoader)
    except yaml.YAMLError as error:
        # PyYAML's formatted exception can include excerpts of authored text.
        mark = getattr(error, "problem_mark", None)
        if mark is not None:
            raise yaml_error(mark, "invalid YAML syntax or structure") from None
        raise NarrativeError("invalid YAML") from None
    except ValueError as error:
        # PyYAML's scanner lets chr() failures for out-of-range escapes escape unwrapped.
        if str(error) != "chr() arg not in range(0x110000)":
            raise
        raise NarrativeError("YAML Unicode escape is out of range") from None
    except RecursionError:
        raise NarrativeError("YAML nesting is too deep") from None


def mapping(value: object, where: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise NarrativeError(f"{where}: expected a mapping")
    return value


def fields(value: object, where: str, required: str, optional: str = "") -> dict[str, object]:
    result = mapping(value, where)
    required_keys = required.split()
    allowed = set(required_keys + optional.split())
    for key in result:
        if key not in allowed:
            label = f" '{key}'" if ID.fullmatch(key) else ""
            raise NarrativeError(f"{where}: unknown field{label}")
    for key in required_keys:
        if key not in result:
            raise NarrativeError(f"{where}: missing '{key}'")
    return result


def identifier(value: object, where: str) -> str:
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise NarrativeError(f"{where}: expected an ID matching {ID.pattern}")
    return value


def text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise NarrativeError(f"{where}: expected nonempty text")
    return value


@dataclass(frozen=True)
class Beat:
    when: Condition
    text: str


@dataclass(frozen=True)
class Offer:
    text: str
    target: str
    when: Condition
    assignments: State


@dataclass(frozen=True)
class Scene:
    text: str
    requires: Condition
    beats: tuple[Beat, ...]
    offers: dict[str, Offer]
    end: bool


@dataclass(frozen=True)
class Story:
    title: str
    start: str
    domains: Condition
    scenes: dict[str, Scene]


def parse_domains(value: object) -> Condition:
    domains = {}
    for key, members in mapping(value, "state").items():
        fact = identifier(key, "state fact")
        where = f"state.{fact}"
        if not isinstance(members, list) or not members:
            raise NarrativeError(f"{where}: domain must be a nonempty list")
        kind = type(members[0])
        if kind not in (str, bool, int) or any(type(item) is not kind for item in members):
            raise NarrativeError(f"{where}: domain must contain only strings, booleans or integers of one type")
        if kind is str and "" in members:
            raise NarrativeError(f"{where}: domain strings must not be empty")
        if len(set(members)) != len(members):
            raise NarrativeError(f"{where}: duplicate domain value")
        domains[fact] = tuple(members)
    return domains


def parse_fact_values(value: object, domains: Condition, where: str, *, alternatives: bool) -> Condition:
    result = {}
    for key, specified in mapping(value, where).items():
        fact = identifier(key, f"{where} fact")
        location = f"{where}.{fact}"
        if fact not in domains:
            raise NarrativeError(f"{location}: undeclared fact")
        domain = domains[fact]
        members = specified if alternatives and isinstance(specified, list) else [specified]
        if not members:
            raise NarrativeError(f"{location}: expected at least one allowed value")
        for member in members:
            if type(member) is not type(domain[0]) or member not in domain:
                raise NarrativeError(f"{location}: value does not match the declared domain and type")
        result[fact] = tuple(members)
    return result


def parse_condition(value: object, domains: Condition, where: str) -> Condition:
    return parse_fact_values(value, domains, where, alternatives=True)


def parse_assignments(value: object, domains: Condition, where: str) -> State:
    assignments = parse_fact_values(value, domains, where, alternatives=False)
    return {fact: allowed[0] for fact, allowed in assignments.items()}


def scene_ref(value: object, scene_ids: set[str], where: str) -> str:
    scene_id = identifier(value, where)
    if scene_id not in scene_ids:
        raise NarrativeError(f"{where}: unknown scene '{scene_id}'")
    return scene_id


def parse_offer(data: dict[str, object], domains: Condition, scene_ids: set[str], where: str) -> Offer:
    return Offer(
        text(data["text"], f"{where}.text"),
        scene_ref(data["to"], scene_ids, f"{where}.to"),
        parse_condition(data.get("when", {}), domains, f"{where}.when"),
        parse_assignments(data.get("set", {}), domains, f"{where}.set"),
    )


def parse_scene(value: object, domains: Condition, scene_ids: set[str], where: str) -> Scene:
    data = fields(value, where, "text", "requires beats choices end")
    beats_data = data.get("beats", [])
    if not isinstance(beats_data, list):
        raise NarrativeError(f"{where}.beats: expected a list")
    beats = []
    for index, item in enumerate(beats_data, start=1):
        location = f"{where}.beats[{index}]"
        beat = fields(item, location, "when text")
        beats.append(Beat(
            parse_condition(beat["when"], domains, f"{location}.when"),
            text(beat["text"], f"{location}.text"),
        ))

    end = data.get("end", False)
    if type(end) is not bool:
        raise NarrativeError(f"{where}.end: expected a boolean")
    choices = mapping(data.get("choices", {}), f"{where}.choices")
    if end and choices:
        raise NarrativeError(f"{where}: end: true cannot have outgoing choices")
    offers = {}
    for key, item in choices.items():
        choice_id = identifier(key, f"{where}.choices")
        location = f"{where}.choices.{choice_id}"
        offer = fields(item, location, "text to", "when set")
        offers[choice_id] = parse_offer(offer, domains, scene_ids, location)
    return Scene(
        text(data["text"], f"{where}.text"),
        parse_condition(data.get("requires", {}), domains, f"{where}.requires"),
        tuple(beats), offers, end,
    )


def parse_story(value: object) -> Story:
    data = fields(value, "story", "version title start scenes", "state storylets notes")
    version = data["version"]
    if type(version) is not int or version != 1:
        raise NarrativeError("version: expected integer 1")
    if "notes" in data and not isinstance(data["notes"], str):
        raise NarrativeError("notes: expected text")
    title = text(data["title"], "title")
    domains = parse_domains(data.get("state", {}))
    scene_data = mapping(data["scenes"], "scenes")
    if not scene_data:
        raise NarrativeError("scenes: expected at least one scene")
    scene_ids = {identifier(key, "scenes") for key in scene_data}
    start = scene_ref(data["start"], scene_ids, "start")
    scenes = {
        scene_id: parse_scene(item, domains, scene_ids, f"scenes.{scene_id}")
        for scene_id, item in scene_data.items()
    }

    # Mount storylets after the local choices, in YAML declaration order.
    for key, item in mapping(data.get("storylets", {}), "storylets").items():
        offer_id = identifier(key, "storylets")
        where = f"storylets.{offer_id}"
        storylet = fields(item, where, "at text to", "when set")
        offer = parse_offer(storylet, domains, scene_ids, where)
        hosts = storylet["at"]
        if not isinstance(hosts, list) or not hosts:
            raise NarrativeError(f"{where}.at: expected a nonempty list of scene IDs")
        seen = set()
        for host in hosts:
            host_id = scene_ref(host, scene_ids, f"{where}.at")
            if host_id in seen:
                raise NarrativeError(f"{where}.at: duplicate host scene '{host_id}'")
            seen.add(host_id)
            scene = scenes[host_id]
            if scene.end:
                raise NarrativeError(f"{where}: cannot appear at end scene '{host_id}'")
            if offer_id in scene.offers:
                raise NarrativeError(f"{where}: duplicate offer ID at scene '{host_id}'")
            scene.offers[offer_id] = offer
    return Story(title, start, domains, scenes)


def load_story(path: Path) -> Story:
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise NarrativeError("expected a regular story file")
        source = path.read_text(encoding="utf-8-sig")
    except OSError as error:
        raise NarrativeError(f"cannot read story file: {error.strerror or 'I/O error'}") from None
    except UnicodeDecodeError:
        raise NarrativeError("expected a UTF-8 story file") from None
    return parse_story(load_yaml(source))


@dataclass(frozen=True)
class Position:
    scene: str
    state: State


def matches(condition: Condition, state: State) -> bool:
    return all(state[fact] in allowed for fact, allowed in condition.items())


def enter(story: Story, scene_id: str, state: State) -> Position:
    unmet = tuple(fact for fact, allowed in story.scenes[scene_id].requires.items()
                  if state[fact] not in allowed)
    if unmet:
        raise EntryError(scene_id, unmet)
    return Position(scene_id, state)


def opening(story: Story) -> Position:
    return enter(story, story.start, {fact: domain[0] for fact, domain in story.domains.items()})


def available_offers(story: Story, position: Position) -> dict[str, Offer]:
    return {
        choice_id: offer
        for choice_id, offer in story.scenes[position.scene].offers.items()
        if matches(offer.when, position.state)
    }


def step(story: Story, position: Position, choice_id: str) -> Position:
    identifier(choice_id, "choice")
    scene = story.scenes[position.scene]
    if scene.end:
        raise NarrativeError(f"choice '{choice_id}' cannot follow end scene '{position.scene}'")
    offer = scene.offers.get(choice_id)
    if offer is None:
        raise NarrativeError(f"unknown choice '{choice_id}' at scene '{position.scene}'")
    if not matches(offer.when, position.state):
        raise NarrativeError(f"choice '{choice_id}' is not available at scene '{position.scene}'")
    try:
        return enter(story, offer.target, {**position.state, **offer.assignments})
    except EntryError as error:
        raise EntryError(
            offer.target, error.unmet_facts, context=f"choice '{choice_id}' at scene '{position.scene}': ",
        ) from None


class RenderedStep(TypedDict):
    scene: str
    text: str
    state: State
    choices: dict[str, str]
    end: bool


def render(story: Story, position: Position) -> RenderedStep:
    scene = story.scenes[position.scene]
    passages = [scene.text]
    passages.extend(beat.text for beat in scene.beats if matches(beat.when, position.state))
    # Keep one blank line at joins, including when preceding text is a YAML block.
    leading = [passage.rstrip("\n") for passage in passages[:-1]]
    return {
        "scene": position.scene,
        "text": "\n\n".join([*leading, passages[-1]]),
        "state": position.state.copy(),
        "choices": {choice_id: offer.text for choice_id, offer in available_offers(story, position).items()},
        "end": scene.end,
    }


def replay(story: Story, route: list[str]) -> list[Position]:
    position = opening(story)
    positions = [position]
    for index, choice_id in enumerate(route, start=1):
        try:
            position = step(story, position, choice_id)
        except NarrativeError as error:
            raise NarrativeError(f"decision {index}: {error}") from None
        positions.append(position)
    return positions


def format_trace(title: str, steps: list[RenderedStep], route: list[str]) -> str:
    sections = [title, f"Route: {' -> '.join(route) if route else '(start)'}"]
    for index, item in enumerate(steps):
        lines = [
            f"[{index}] {item['scene']}",
            item["text"].rstrip("\n"),
            f"State: {json.dumps(item['state'], ensure_ascii=False)}",
        ]
        if item["choices"]:
            lines.append("Choices:")
            lines.extend(f"  {key}: {label}" for key, label in item["choices"].items())
        else:
            lines.append("End." if item["end"] else "No choices available.")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def play_story(story: Story, prefix: list[str]) -> int:
    position = replay(story, prefix)[-1]
    route = prefix.copy()
    while True:
        current = render(story, position)
        print(current["text"].rstrip("\n"))
        if current["end"]:
            print("\nEnd.")
            return 0
        choices = current["choices"]
        if choices:
            print("\nChoices:")
            for choice_id, label in choices.items():
                print(f"  {choice_id}: {label}")

        # Trial steps leave the current position unchanged and do not filter the menu.
        for choice_id in choices:
            try:
                step(story, position, choice_id)
            except EntryError:
                continue
            break
        else:
            print("\nDead end: no valid choices. Route:", " ".join(route) or "(start)")
            return 1

        while True:
            try:
                choice_id = input("Choice ID (:quit to pause): ").strip()
            except EOFError:
                choice_id = ":quit"
            if choice_id == ":quit":
                print("\nPaused. Route:", " ".join(route) or "(start)")
                return 0
            if choice_id not in choices:
                print("Choose a listed choice ID.", file=sys.stderr)
                continue
            try:
                position = step(story, position, choice_id)
            except EntryError:
                print("That choice could not continue the story. Try another listed choice or :quit.", file=sys.stderr)
                continue
            route.append(choice_id)
            print()
            break


@dataclass
class Visit:
    position: Position
    predecessor: tuple[int, str] | None
    incoming: set[int] = field(default_factory=set)
    has_exit: bool = False


@dataclass
class EntryFailure:
    source: int
    message: str
    count: int = 1


def route_to(visits: list[Visit], index: int, failing_choice: str | None = None) -> str:
    route = [] if failing_choice is None else [failing_choice]
    while (predecessor := visits[index].predecessor) is not None:
        index, choice_id = predecessor
        route.append(choice_id)
    return " -> ".join(reversed(route)) if route else "(start)"


def finishing_positions(visits: list[Visit], endings: list[int]) -> set[int]:
    can_finish = set(endings)
    pending = endings.copy()
    while pending:
        for source in visits[pending.pop()].incoming:
            if source not in can_finish:
                can_finish.add(source)
                pending.append(source)
    return can_finish


def coverage_findings(
    scene_id: str,
    scene: Scene,
    seen_choices: set[tuple[str, str]],
    seen_beats: set[tuple[str, int]],
    complete: bool,
) -> list[str]:
    guards = [
        (f"choice '{choice_id}'", offer.when, (scene_id, choice_id) in seen_choices)
        for choice_id, offer in scene.offers.items()
    ]
    guards.extend(
        (f"beat {number}", beat.when, (scene_id, number) in seen_beats)
        for number, beat in enumerate(scene.beats, start=1)
    )
    findings = []
    for label, condition, seen in guards:
        conflicts = [
            fact for fact, allowed in condition.items()
            if fact in scene.requires and set(allowed).isdisjoint(scene.requires[fact])
        ]
        location = f"{label} at scene '{scene_id}'"
        if conflicts:
            reason = f"when contradicts requires on {', '.join(conflicts)}"
            if complete:
                findings.append(f"Unreachable {location}: {reason}")
            else:
                # A static contradiction does not depend on finishing the search.
                findings.append(f"Impossible condition for {location}: {reason}")
        elif complete and not seen:
            findings.append(f"Unreachable {location}")
    return findings


def check_story(story: Story, limit: int) -> int:
    try:
        initial = opening(story)
    except EntryError as error:
        raise NarrativeError(f"start entry: {error}") from None

    def key(position: Position) -> tuple[str, tuple[Scalar, ...]]:
        return position.scene, tuple(position.state[fact] for fact in story.domains)

    visits = [Visit(initial, None)]
    indices = {key(initial): 0}
    reached: dict[str, int] = {}
    seen_choices: set[tuple[str, str]] = set()
    seen_beats: set[tuple[str, int]] = set()
    failures: dict[tuple[str, str, tuple[str, ...]], EntryFailure] = {}
    complete = True

    # Appending new positions to the end of visits makes this a FIFO traversal.
    for index, visit in enumerate(visits):
        position = visit.position
        scene_id = position.scene
        reached.setdefault(scene_id, index)
        for number, beat in enumerate(story.scenes[scene_id].beats, start=1):
            if matches(beat.when, position.state):
                seen_beats.add((scene_id, number))
        for choice_id in available_offers(story, position):
            seen_choices.add((scene_id, choice_id))
            try:
                target = step(story, position, choice_id)
            except EntryError as error:
                failure_key = (scene_id, choice_id, error.unmet_facts)
                if failure_key in failures:
                    failures[failure_key].count += 1
                else:
                    failures[failure_key] = EntryFailure(index, str(error))
                continue
            target_key = key(target)
            if target_key not in indices:
                if len(visits) == limit:
                    complete = False
                    break
                indices[target_key] = len(visits)
                visits.append(Visit(target, (index, choice_id)))
            visits[indices[target_key]].incoming.add(index)
            visit.has_exit = True
        if not complete:
            break

    if complete:
        print(f"Checked {len(visits)} reachable positions.")
    else:
        print(f"Check incomplete: found {len(visits)} reachable positions; another would exceed --limit {limit}.")

    endings = [index for index, visit in enumerate(visits) if story.scenes[visit.position.scene].end]
    reported_endings: set[str] = set()
    for index in endings:
        scene_id = visits[index].position.scene
        if scene_id not in reported_endings:
            reported_endings.add(scene_id)
            print(f"Ending '{scene_id}': route {route_to(visits, index)}")

    problems = bool(failures)
    for (_, choice_id, _), failure in failures.items():
        count = f" ({failure.count} affected positions)" if failure.count > 1 else ""
        print(f"Entry failure{count}: {failure.message}; route {route_to(visits, failure.source, choice_id)}")

    if complete:
        can_finish = finishing_positions(visits, endings)
        blocked: dict[tuple[str, str], list[int]] = {}
        for index, visit in enumerate(visits):
            if index not in can_finish:
                kind = "Trap" if visit.has_exit else "Dead end"
                blocked.setdefault((visit.position.scene, kind), []).append(index)
        for (scene_id, kind), indices_at_scene in blocked.items():
            count = f" ({len(indices_at_scene)} affected positions)" if len(indices_at_scene) > 1 else ""
            route = route_to(visits, indices_at_scene[0])
            reason = "no path to an ending" if kind == "Trap" else "no choice leads to a valid arrival"
            print(f"{kind}{count} at scene '{scene_id}': {reason}; route {route}")
        problems = problems or bool(blocked)

    for scene_id, scene in story.scenes.items():
        if complete and scene_id not in reached:
            print(f"Unreachable scene '{scene_id}'")
            problems = True
        findings = coverage_findings(scene_id, scene, seen_choices, seen_beats, complete)
        if findings:
            for finding in findings:
                print(finding)
            if scene_id in reached:
                print(f"  Example route to scene '{scene_id}': {route_to(visits, reached[scene_id])}")
            problems = True

    if not complete:
        print("Unreachable content and traps not assessed.")
        return 3
    print("Check found problems." if problems else "Check clean.")
    return int(problems)


def positive_limit(value: str) -> int:
    try:
        limit = int(value)
    except ValueError:
        limit = 0
    if limit <= 0:
        raise argparse.ArgumentTypeError("limit must be a positive integer")
    return limit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    trace = commands.add_parser("trace", help="Replay a sequence of choice IDs from the start")
    trace.add_argument("file", metavar="FILE", type=Path, help="Path to the story YAML file")
    trace.add_argument("route", metavar="choice_id", nargs="*", help="Ordered choice IDs to replay")
    trace.add_argument("--json", action="store_true", help="Emit the title and rendered steps as JSON")
    check = commands.add_parser("check", help="Explore reachable scene and state pairs")
    check.add_argument("file", metavar="FILE", type=Path, help="Path to the story YAML file")
    check.add_argument(
        "--limit", metavar="N", type=positive_limit, default=DEFAULT_LIMIT,
        help=f"Maximum number of distinct positions to explore (default: {DEFAULT_LIMIT:,})",
    )
    play = commands.add_parser(
        "play", help="Preview the story interactively",
        description="Enter a listed choice ID at each turn. Type :quit or send EOF to pause and print the route.",
    )
    play.add_argument("file", metavar="FILE", type=Path, help="Path to the story YAML file")
    play.add_argument("route", metavar="choice_id", nargs="*", help="Ordered choice IDs to replay before playing")
    args = parser.parse_args(argv)
    try:
        story = load_story(args.file)
        if args.command == "check":
            return check_story(story, args.limit)
        if args.command == "play":
            return play_story(story, args.route)
        steps = [render(story, position) for position in replay(story, args.route)]
        try:
            if args.json:
                output = json.dumps({"title": story.title, "steps": steps}, ensure_ascii=False)
            else:
                output = format_trace(story.title, steps, args.route)
        except ValueError:
            raise NarrativeError("trace values cannot be rendered") from None
    except NarrativeError as error:
        print(f"{parser.prog}: {str(args.file)!r}: {error}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
