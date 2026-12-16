import io
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cordee import install
from tests.helpers import CORDEE, ROOT, repo, run

SKILL = ROOT / "skills" / "rope" / "SKILL.md"
WINDOWS = os.name == "nt"


def linked(place):
    """A symlink, or on Windows the junction install makes there."""
    if WINDOWS:
        return os.path.lexists(place) and os.lstat(place).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    return place.is_symlink()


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
        self.assertTrue(linked(link))
        self.assertEqual(link.resolve(), (ROOT / "skills" / "rope").resolve())
        if not WINDOWS:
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
                self.assertTrue(linked(home / ".agents" / "skills" / "rope"))
                self.assertFalse((home / ".claude").exists())

    def test_install_links_into_copilot_skills_for_copilot_in_vscode(self):
        (self.home / ".copilot").mkdir()
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(linked(self.home / ".copilot" / "skills" / "rope"))
        self.assertFalse((self.home / ".agents").exists())

    def test_install_links_into_gemini_config_for_agy(self):
        (self.home / ".gemini" / "antigravity-cli").mkdir(parents=True)
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(linked(self.home / ".gemini" / "config" / "skills" / "rope"))
        self.assertFalse((self.home / ".agents").exists())

    def test_install_says_when_no_agent_is_found(self):
        result = run(self.repo, "install")
        self.assertIn("No agent found", result.stdout)

    def test_install_twice_replaces_its_links(self):
        (self.home / ".agents" / "skills").mkdir(parents=True)
        run(self.repo, "install")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(linked(self.home / ".agents" / "skills" / "rope"))

    def test_install_leaves_a_real_file_alone(self):
        bin_dir = self.home / ".local" / "bin"
        bin_dir.mkdir(parents=True)
        (bin_dir / "cordee").write_text("mine")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((bin_dir / "cordee").read_text(), "mine")
        self.assertIn("move it away", result.stdout)

    def test_install_says_to_add_the_bin_folder_to_path(self):
        (self.home / ".claude").mkdir()
        result = run(self.repo, "install")
        self.assertIn(f"Add {self.home / '.local' / 'bin'}", result.stdout)
        if WINDOWS:
            self.assertIn("restart your editor", result.stdout)

    def test_launchers_run_the_clone_script(self):
        cmd = install.cmd_launcher(CORDEE)
        self.assertTrue(cmd.startswith("@rem cordee launcher\r\n"))
        self.assertIn(f'set "CORDEE={CORDEE}"', cmd)
        sh = install.sh_launcher(CORDEE)
        self.assertTrue(sh.startswith("#!/bin/sh\n# cordee launcher\n"))
        self.assertIn('for python in "py -3" python python3; do', sh)
        self.assertIn(f"'{CORDEE.as_posix()}'", sh)

    def test_launcher_replaces_its_own_sh_launcher(self):
        place = Path(self.tmp.name) / "cordee"
        with redirect_stdout(io.StringIO()):
            self.assertTrue(install.launcher(install.sh_launcher(CORDEE), place, "utf-8"))
            self.assertTrue(install.launcher(install.sh_launcher(CORDEE), place, "utf-8"))

    @unittest.skipUnless(shutil.which("sh"), "no sh")
    def test_sh_launcher_runs_cordee(self):
        script = Path(self.tmp.name) / "cordee-sh"
        script.write_text(install.sh_launcher(CORDEE), encoding="utf-8", newline="\n")
        result = subprocess.run(["sh", str(script), "--version"], capture_output=True, text=True)
        self.assertTrue(result.stdout.startswith("cordee 5."), result.stdout + result.stderr)

    @unittest.skipUnless(WINDOWS, "Windows only")
    def test_install_writes_launchers_on_windows(self):
        (self.home / ".claude").mkdir()
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        bin_dir = self.home / ".local" / "bin"
        self.assertTrue((bin_dir / "cordee").is_file())
        version = subprocess.run([str(bin_dir / "cordee.cmd"), "--version"], capture_output=True, text=True)
        self.assertTrue(version.stdout.startswith("cordee 5."), version.stdout + version.stderr)

    @unittest.skipUnless(WINDOWS, "Windows only")
    def test_install_makes_a_junction_on_windows(self):
        (self.home / ".claude").mkdir()
        run(self.repo, "install")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        skill = self.home / ".claude" / "skills" / "rope"
        self.assertTrue(linked(skill))
        self.assertEqual(skill.resolve(), (ROOT / "skills" / "rope").resolve())

    @unittest.skipUnless(WINDOWS, "Windows only")
    def test_install_leaves_a_real_launcher_alone(self):
        bin_dir = self.home / ".local" / "bin"
        bin_dir.mkdir(parents=True)
        (bin_dir / "cordee.cmd").write_text("mine")
        result = run(self.repo, "install")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((bin_dir / "cordee.cmd").read_text(), "mine")
        self.assertIn("not ours", result.stdout)

    @unittest.skipUnless(WINDOWS, "Windows only")
    def test_launcher_keeps_an_accented_path(self):
        script = Path("C:/Users/J\u00e9r\u00f4me Dupont/cordee/bin/cordee")
        place = Path(self.tmp.name) / "cordee.cmd"
        with redirect_stdout(io.StringIO()):
            install.launcher(install.cmd_launcher(script), place, "oem")
        self.assertIn(str(script), place.read_bytes().decode("oem"))


class SkillTest(unittest.TestCase):
    def test_skill_is_short(self):
        self.assertLess(len(SKILL.read_text().splitlines()), 40)

    def test_skill_names_every_command(self):
        text = SKILL.read_text()
        self.assertIn("cordee rope <zones>", text)
        for command in ("measure", "seal", "answer", "check", "tag", "skip"):
            self.assertIn(f"cordee rope {command}", text)

    def test_skill_saves_the_intent_in_any_shell(self):
        text = SKILL.read_text()
        self.assertIn("cordee rope intent '<intent>'", text)
        self.assertNotIn("printf", text)
