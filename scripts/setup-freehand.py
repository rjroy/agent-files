#!/usr/bin/env python3
"""Connect this repository's skills to Freehand.

Freehand only discovers personal skills from one fixed directory, ~/.freehand/skills
(or $FREEHAND_HOME/skills), and project skills from <repo>/.agents/skills and
<repo>/.freehand/skills. Plugin-style collections (plugins/NAME/skills/...) are not on
that search path, so this script links each discovered skill directory into the personal
skills directory by name, letting a later root replace an earlier one of the same name --
the same precedence Freehand itself applies to person vs. project skills.

Preview performs no writes. Apply only after reviewing the plan:

    ./scripts/setup-freehand.py            # preview
    ./scripts/setup-freehand.py --apply   # write the links

Idempotent: rerunning it only adds missing links and leaves correct ones untouched.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

HELP = __doc__


def resolve_repository() -> Path:
    return Path(__file__).resolve().parent.parent


def has_skill_file(directory: Path) -> bool:
    """Freehand discovers skills one level deep (root/*/SKILL.md), so a root qualifies
    when it directly holds a SKILL.md or a subdirectory that does."""
    if not directory.is_dir():
        return False
    if (directory / "SKILL.md").is_file():
        return True
    return any(entry.is_dir() and (entry / "SKILL.md").is_file() for entry in directory.iterdir())


def discover_skill_roots(repository: Path) -> list[Path]:
    """Same roots the OpenCode setup discovers: repo .agents/skills, skills, and each
    plugin's skills directory that actually contains a SKILL.md."""
    roots = [repository / ".agents" / "skills", repository / "skills"]
    plugins = repository / "plugins"
    if plugins.is_dir():
        for plugin in sorted(plugins.iterdir()):
            if plugin.is_dir():
                roots.append(plugin / "skills")
    canonical: list[Path] = []
    for root in roots:
        resolved = root.resolve()
        if has_skill_file(resolved) and resolved not in canonical:
            canonical.append(resolved)
    return canonical


def discover_skills(roots: list[Path]) -> dict[str, Path]:
    """One entry per skill name; a later root replaces an earlier one."""
    found: dict[str, Path] = {}
    for root in roots:
        try:
            entries = sorted(root.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir() and (entry / "SKILL.md").is_file():
                found[entry.name] = entry.resolve()
    return found


def link_state(target: Path, source: Path) -> str:
    """'correct', 'missing', or a reason to refuse."""
    try:
        stat = os.lstat(target)
    except FileNotFoundError:
        return "missing"
    if not os.path.islink(target):
        return f"refusing existing non-symlink path: {target}"
    linked = Path(os.readlink(target))
    if not linked.is_absolute():
        linked = target.parent / linked
    linked = linked.resolve() if linked.exists() else linked
    if linked == source.resolve() or linked == source:
        return "correct"
    return f"refusing conflicting link: {target} -> {os.readlink(target)}"


def plan(repository: Path, home: Path) -> dict:
    roots = discover_skill_roots(repository)
    skills = discover_skills(roots)
    skills_dir = home / "skills"
    actions = []
    for name in sorted(skills):
        target = skills_dir / name
        source = skills[name]
        state = link_state(target, source)
        actions.append((name, target, source, state))
    # Freehand injects $FREEHAND_HOME/AGENTS.md into every session as the person's
    # global instructions; the shared guidance lives in AGENTS.md, same as OpenCode.
    global_links = [(home / "AGENTS.md", (repository / "AGENTS.md").resolve())]
    return {"roots": roots, "skills_dir": skills_dir, "actions": actions,
            "global_links": global_links}


def apply(p: dict) -> list[str]:
    done = []
    skills_dir: Path = p["skills_dir"]
    skills_dir.mkdir(parents=True, exist_ok=True)
    for target, source in p["global_links"]:
        if not source.is_file():
            print(f"Skip  {target.name}: no source at {source}", file=sys.stderr)
            continue
        state = link_state(target, source)
        if state == "correct":
            print(f"Keep  {target.name}")
            continue
        if state != "missing":
            raise SystemExit(f"{state}\nNothing was written: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.parent / ".AGENTS.md.tmp-link"
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        os.symlink(source, tmp)
        os.replace(tmp, target)
        done.append(f"Linked {target.name} -> {source}")
    for name, target, source, state in p["actions"]:
        if state == "correct":
            continue
        if state != "missing":
            raise SystemExit(f"{state}\nNothing was written for this skill: {target}")
        tmp = target.parent / f".{name}.tmp-link"
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        os.symlink(source, tmp)
        os.replace(tmp, target)  # atomic; will not clobber a concurrent creation
        done.append(f"Linked {target.name} -> {source}")
    return done


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="setup-freehand.py", description=HELP)
    parser.add_argument("--apply", action="store_true", help="write the planned links")
    parser.add_argument("--home", default=None, help="Freehand home (default: $FREEHAND_HOME or ~/.freehand)")
    args = parser.parse_args(argv)

    repository = resolve_repository()
    if args.home:
        home = Path(args.home).expanduser()
    else:
        home = Path(os.environ.get("FREEHAND_HOME") or Path.home() / ".freehand")

    p = plan(repository, home)
    verb = "Link" if args.apply else "Would link"
    kept = 0
    for name, target, source, state in p["actions"]:
        if state == "correct":
            print(f"Keep  {target.name}")
            kept += 1
        elif state == "missing":
            print(f"{verb} {target.name} -> {source}")
        else:
            print(state, file=sys.stderr)
    for target, source in p["global_links"]:
        state = link_state(target, source)
        if state == "missing":
            print(f"Would link {target} -> {source}")
        elif state == "correct":
            print(f"Keep  {target}")
        else:
            print(state, file=sys.stderr)
    print(f"\nSkill roots: {len(p['roots'])}  skills: {len(p['actions'])}  already linked: {kept}")
    if args.apply:
        done = apply(p)
        print(f"Applied {len(done)} link(s) to {p['skills_dir']}" if done else "Nothing to do.")
    else:
        missing = sum(1 for a in p["actions"] if a[3] == "missing")
        print("Preview only. Rerun with --apply to write." if missing else "Everything is already linked.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
