#!/usr/bin/env python3
"""Preview links from this checkout to Codex. Use --apply to create missing links."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def discover_skills(repository: Path) -> dict[str, Path]:
    """As in Freehand setup, later roots win by skill directory name."""
    roots = [repository / ".agents" / "skills", repository / "skills"]
    roots.extend(sorted((repository / "plugins").glob("*/skills")))
    skills = {}
    for root in roots:
        if root.is_dir():
            for entry in root.iterdir():
                if (entry / "SKILL.md").is_file():
                    skills[entry.name] = entry.resolve(strict=True)
    return skills


def plan(repository: Path, home: Path) -> dict[Path, Path]:
    instructions = repository / "AGENTS.md"
    if not instructions.is_file():
        raise ValueError(f"Missing shared instructions at {instructions}")
    skills_dir = home / "skills"
    for directory in (home, skills_dir):
        if (directory.is_symlink() or directory.exists()) and not directory.is_dir():
            raise ValueError(f"Expected a directory at {directory}")
    destination = skills_dir.resolve()
    if destination == repository or repository in destination.parents:
        raise ValueError(f"Refusing to install into the checkout at {skills_dir}")

    links = {home / "AGENTS.md": instructions}
    personal = Path.home() / ".agents" / "skills"
    for name, source in sorted(discover_skills(repository).items()):
        # A checkout at ~/.agents already exposes its standalone skills to Codex.
        visible = personal / name
        if visible.is_dir() and visible.samefile(source):
            print(f"Already visible  {visible}")
            continue
        links[skills_dir / name] = source

    missing = {}
    for target, source in links.items():
        if target.is_symlink():
            if not target.exists() or not target.samefile(source):
                raise ValueError(f"Conflicting link at {target} -> {os.readlink(target)}")
            print(f"Keep  {target} -> {source}")
        elif target.exists():
            raise ValueError(f"Refusing to replace existing path at {target}")
        else:
            missing[target] = source
    return missing


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--apply", action="store_true", help="create missing links")
    parser.add_argument("--home", help="Codex home (default $CODEX_HOME or ~/.codex)")
    args = parser.parse_args()

    try:
        home = Path(args.home or os.environ.get("CODEX_HOME") or "~/.codex").expanduser().absolute()
        missing = plan(Path(__file__).resolve().parent.parent, home)
        if not missing:
            print("Nothing to do.")
        elif not args.apply:
            for target, source in missing.items():
                print(f"Would link  {target} -> {source}")
            print(f"Preview only. Rerun with --apply to create {len(missing)} link(s).")
        else:
            for target, source in missing.items():
                target.parent.mkdir(parents=True, exist_ok=True)
                # Direct creation fails if another process has claimed the path.
                target.symlink_to(source, target_is_directory=source.is_dir())
                print(f"Linked  {target} -> {source}")
            print(f"Created {len(missing)} link(s) in {home}.")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Codex setup failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
