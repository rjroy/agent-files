"""Offline tests for scripts/setup-freehand.py. No network, no real Freehand home."""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "setup-freehand.py"


def load_module():
    spec = importlib.util.spec_from_file_location("setup_freehand", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


setup = load_module()


def write_skill(root: Path, name: str) -> None:
    skill = root / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(f"# {name}\n")


class SetupFreehandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="freehand setup test ")
        self.repo = Path(self.tmp) / "repository"
        self.home = Path(self.tmp) / "freehand home"
        (self.repo / "scripts").mkdir(parents=True)

    def test_discovery_and_apply(self):
        write_skill(self.repo / ".agents" / "skills", "alpha")
        write_skill(self.repo / "plugins" / "one" / "skills", "beta")
        write_skill(self.repo / "plugins" / "empty", "ignored")  # no SKILL.md
        plan = setup.plan(self.repo, self.home)
        self.assertEqual(sorted(setup.discover_skills(plan["roots"])), ["alpha", "beta"])
        setup.apply(plan)
        self.assertTrue((self.home / "skills" / "alpha" / "SKILL.md").is_file())
        self.assertTrue((self.home / "skills" / "beta" / "SKILL.md").is_file())

    def test_later_root_replaces_earlier(self):
        write_skill(self.repo / ".agents" / "skills", "dupe")
        write_skill(self.repo / "plugins" / "later" / "skills", "dupe")
        plan = setup.plan(self.repo, self.home)
        self.assertEqual(setup.discover_skills(plan["roots"])["dupe"],
                         (self.repo / "plugins" / "later" / "skills" / "dupe").resolve())

    def test_apply_is_idempotent(self):
        write_skill(self.repo / ".agents" / "skills", "alpha")
        plan = setup.plan(self.repo, self.home)
        setup.apply(plan)
        second = setup.plan(self.repo, self.home)
        self.assertTrue(all(state == "correct" for _, _, _, state in second["actions"]))
        self.assertEqual(setup.apply(second), [])

    def test_global_agents_md_link(self):
        write_skill(self.repo / ".agents" / "skills", "alpha")
        (self.repo / "COMMON.md").write_text("# Shared guidance\n")
        plan = setup.plan(self.repo, self.home)
        setup.apply(plan)
        target, source = plan["global_links"][0]
        self.assertEqual(target, self.home / "AGENTS.md")
        self.assertTrue(target.is_symlink())
        self.assertEqual(target.resolve(), source)
        self.assertEqual(target.read_text(), "# Shared guidance\n")
        # rerunning keeps it
        self.assertEqual(setup.apply(setup.plan(self.repo, self.home)), [])

    def test_refuses_non_symlink_path(self):
        write_skill(self.repo / ".agents" / "skills", "alpha")
        (self.home / "skills").mkdir(parents=True)
        real = self.home / "skills" / "alpha"
        real.write_text("not a link\n")
        with self.assertRaises(SystemExit):
            setup.plan(self.repo, self.home)
            setup.apply(setup.plan(self.repo, self.home))
        self.assertEqual(real.read_text(), "not a link\n")  # untouched


if __name__ == "__main__":
    unittest.main()
