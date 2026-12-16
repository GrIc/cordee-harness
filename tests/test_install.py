import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import CORDEE, ROOT, repo, run

SKILL = ROOT / "skills" / "rope" / "SKILL.md"


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = repo(self.tmp.name)
        self.home = Path(self.tmp.name) / "home"

    def test_install_links_into_existing_skill_dirs(self):
        (self.home / ".claude").mkdir()
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        link = self.home / ".claude" / "skills" / "rope"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), (ROOT / "skills" / "rope").resolve())
        self.assertEqual((self.home / ".local" / "bin" / "cordee").resolve(), CORDEE.resolve())
        self.assertFalse((self.home / ".agents").exists())
        self.assertIn(str(link), result.stdout)
        self.assertEqual(os.listdir(self.repo), [".git"])

    def test_install_links_into_agents_skills_for_each_tool_that_reads_it(self):
        for tool in (".codex", ".config/opencode", ".cursor"):
            with self.subTest(tool=tool):
                home = Path(self.tmp.name) / "home"
                for name in (".agents", ".codex", ".config", ".cursor", ".local"):
                    shutil.rmtree(home / name, ignore_errors=True)
                (home / tool).mkdir(parents=True)
                result = run(self.repo, "install")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((home / ".agents" / "skills" / "rope").is_symlink())
                self.assertFalse((home / ".claude").exists())

    def test_install_links_into_copilot_skills_for_copilot_in_vscode(self):
        (self.home / ".copilot").mkdir()
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.home / ".copilot" / "skills" / "rope").is_symlink())
        self.assertFalse((self.home / ".agents").exists())

    def test_install_links_into_gemini_config_for_agy(self):
        (self.home / ".gemini" / "antigravity-cli").mkdir(parents=True)
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.home / ".gemini" / "config" / "skills" / "rope").is_symlink())
        self.assertFalse((self.home / ".agents").exists())

    def test_install_says_when_no_agent_is_found(self):
        result = run(self.repo, "install")
        self.assertIn("No agent found", result.stdout)

    def test_install_twice_replaces_its_links(self):
        (self.home / ".agents" / "skills").mkdir(parents=True)
        run(self.repo, "install")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.home / ".agents" / "skills" / "rope").is_symlink())

    def test_install_leaves_a_real_file_alone(self):
        bin_dir = self.home / ".local" / "bin"
        bin_dir.mkdir(parents=True)
        (bin_dir / "cordee").write_text("mine")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((bin_dir / "cordee").read_text(), "mine")
        self.assertIn("not a link", result.stdout)


class SkillTest(unittest.TestCase):
    def test_skill_is_short(self):
        self.assertLess(len(SKILL.read_text().splitlines()), 40)

    def test_skill_names_every_command(self):
        text = SKILL.read_text()
        self.assertIn("cordee rope <zones>", text)
        for command in ("measure", "seal", "answer", "check", "tag", "skip"):
            self.assertIn(f"cordee rope {command}", text)
