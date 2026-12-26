"""Exercise the Codex setup CLI offline in private checkouts and profiles."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "setup-codex.py"


class SetupCodexTests(unittest.TestCase):
    def setUp(self):
        root = Path("/tmp/opencode")
        root.mkdir(mode=0o700, exist_ok=True)
        temp = tempfile.TemporaryDirectory(prefix="codex setup ", dir=root)
        self.base = Path(temp.name)
        self.addCleanup(lambda: self.assertFalse(self.base.exists()))
        self.addCleanup(temp.cleanup)
        self.user = self.base / "user"
        self.user.mkdir()
        self.home = self.user / ".codex"
        self.env = {
            "HOME": str(self.user),
            "USERPROFILE": str(self.user),
            "TMPDIR": str(self.base),
            "XDG_CONFIG_HOME": str(self.base / "config"),
            "XDG_CACHE_HOME": str(self.base / "cache"),
            "XDG_DATA_HOME": str(self.base / "data"),
            "XDG_STATE_HOME": str(self.base / "state"),
            "XDG_RUNTIME_DIR": str(self.base / "runtime"),
        }
        self.repo = self.base / "repository"
        (self.repo / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, self.repo / "scripts")
        (self.repo / "AGENTS.md").write_text("# Shared instructions\n")

    def setup_cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, self.repo / "scripts" / SCRIPT.name, *args],
            cwd=self.base, env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result.stdout if success else result.stderr

    def skill(self, path):
        directory = self.repo / path
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text("# Fixture\n")
        return directory

    def test_preview_apply_and_repeat(self):
        sources = [
            self.skill(".agents/skills/local"),
            self.skill("skills/standalone"),
            self.skill("plugins/z/skills/shared"),
        ]
        self.skill("plugins/a/skills/shared")
        (self.repo / "skills" / "ignored").mkdir()
        preview = self.setup_cli()
        self.assertIn(str(self.home / "AGENTS.md"), preview)
        self.assertIn(str(sources[-1]), preview)
        self.assertFalse(self.home.exists())

        self.setup_cli("--apply")
        skills = self.home / "skills"
        self.assertEqual(set(skills.iterdir()), {skills / source.name for source in sources})
        for source in sources:
            self.assertEqual((skills / source.name).resolve(), source)
        instructions = self.home / "AGENTS.md"
        self.assertEqual(instructions.resolve(), self.repo / "AGENTS.md")
        links = [instructions, *sorted(skills.iterdir())]
        before = [link.lstat().st_ctime_ns for link in links]
        self.assertIn("Nothing to do", self.setup_cli("--apply"))
        self.assertEqual(before, [link.lstat().st_ctime_ns for link in links])

    def test_checkout_in_personal_skills_path(self):
        self.repo = self.repo.rename(self.user / ".agents")
        self.skill("skills/local")
        self.skill("skills/browser")
        plugin = self.skill("plugins/extra/skills/plugin")
        skills = self.home / "skills"
        skills.mkdir(parents=True)
        browser = skills / "browser"
        browser.symlink_to(self.base)
        instructions = self.home / "AGENTS.md"
        instructions.symlink_to("../.agents/AGENTS.md")

        self.setup_cli("--apply")
        self.assertEqual(os.readlink(instructions), "../.agents/AGENTS.md")
        self.assertFalse((skills / "local").is_symlink())
        self.assertEqual(browser.resolve(), self.base)
        self.assertEqual((skills / "plugin").resolve(), plugin)
        self.assertFalse((self.repo / "skills" / "plugin").is_symlink())

    def test_home_overrides(self):
        profile = self.base / "profile"
        self.env["CODEX_HOME"] = str(profile)
        self.setup_cli("--apply", "--home", "~/custom")
        self.assertTrue((self.user / "custom" / "AGENTS.md").is_symlink())
        self.assertFalse(profile.exists())
        self.setup_cli("--apply")
        self.assertTrue((profile / "AGENTS.md").is_symlink())
        self.assertFalse(self.home.exists())

    def test_conflict_stops_all_writes(self):
        self.skill("skills/first")
        self.skill("skills/last")
        conflict = self.home / "skills" / "last"
        conflict.parent.mkdir(parents=True)
        for destination in (self.base, self.base / "absent"):
            with self.subTest(destination=destination):
                conflict.symlink_to(destination)
                self.assertIn(str(conflict), self.setup_cli(success=False))
                self.assertIn(str(conflict), self.setup_cli("--apply", success=False))
                self.assertEqual(os.readlink(conflict), str(destination))
                self.assertFalse((self.home / "AGENTS.md").is_symlink())
                self.assertFalse((conflict.parent / "first").is_symlink())
                conflict.unlink()

    def test_preserve_existing_instructions(self):
        self.skill("skills/example")
        self.home.mkdir()
        instructions = self.home / "AGENTS.md"
        instructions.write_text("Personal guidance\n")
        self.assertIn(str(instructions), self.setup_cli("--apply", success=False))
        self.assertEqual(instructions.read_text(), "Personal guidance\n")
        self.assertFalse((self.home / "skills").exists())

    def test_refuse_skills_directory_redirected_into_checkout(self):
        self.repo = self.repo.rename(self.user / ".agents")
        self.skill("plugins/extra/skills/plugin")
        nested = self.repo / ".agents" / "skills"
        nested.mkdir(parents=True)
        self.home.mkdir()
        skills = self.home / "skills"
        skills.symlink_to(nested, target_is_directory=True)

        self.assertIn(str(skills), self.setup_cli("--apply", success=False))
        self.assertEqual(skills.resolve(), nested)
        self.assertEqual(list(nested.iterdir()), [])
        self.assertFalse((self.home / "AGENTS.md").is_symlink())


if __name__ == "__main__":
    unittest.main()
