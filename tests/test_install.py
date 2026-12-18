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
from tests import helpers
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

    def test_uninstall_removes_what_install_made(self):
        for sign in (".claude", ".codex", ".copilot", ".gemini/config"):
            (self.home / sign).mkdir(parents=True)
        run(self.repo, "install")
        (self.home / ".codex").rmdir()
        result = run(self.repo, "uninstall")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for folder in install.SKILL_DIRS:
            self.assertFalse(os.path.lexists(self.home / folder / "rope"), folder)
            self.assertTrue((self.home / folder).is_dir(), folder)
        self.assertEqual(os.listdir(self.home / ".local" / "bin"), [])
        self.assertTrue((ROOT / "skills" / "rope" / "SKILL.md").is_file())

    def test_uninstall_keeps_the_journals_unless_purged(self):
        (self.home / ".claude").mkdir()
        run(self.repo, "install")
        run(self.repo, "rope")
        cordee_home = self.home / ".cordee"
        result = run(self.repo, "uninstall")
        self.assertIn(f"Kept {cordee_home}", result.stdout)
        self.assertTrue((cordee_home / "workspaces").is_dir())
        for answer in ("", "n\n", "oui\n"):
            result = run(self.repo, "uninstall", "--purge", input=answer)
            self.assertIn("[y/N]", result.stdout)
            self.assertIn(f"Kept {cordee_home}", result.stdout, answer)
        result = run(self.repo, "uninstall", "--purge", input="y\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"Deleted {cordee_home}", result.stdout)
        self.assertFalse(cordee_home.exists())

    def test_uninstall_leaves_what_is_not_ours(self):
        skills = self.home / ".claude" / "skills"
        skills.mkdir(parents=True)
        (skills / "rope").mkdir()
        bin_dir = self.home / ".local" / "bin"
        bin_dir.mkdir(parents=True)
        (bin_dir / "cordee").write_text("mine")
        result = run(self.repo, "uninstall")
        self.assertEqual(result.returncode, 1)
        self.assertTrue((skills / "rope").is_dir())
        self.assertEqual((bin_dir / "cordee").read_text(), "mine")
        self.assertEqual(result.stdout.count("not ours: left as it is"), 2, result.stdout)

    @unittest.skipIf(WINDOWS, "a symlink needs developer mode on Windows")
    def test_uninstall_leaves_a_link_to_another_clone(self):
        skills = self.home / ".claude" / "skills"
        skills.mkdir(parents=True)
        (skills / "rope").symlink_to(self.tmp.name)
        result = run(self.repo, "uninstall")
        self.assertTrue((skills / "rope").is_symlink())
        self.assertIn("not ours: left as it is", result.stdout)

    def test_uninstall_refuses_an_unknown_option(self):
        result = run(self.repo, "uninstall", "--all")
        self.assertEqual(result.returncode, 1)
        self.assertIn("usage: cordee uninstall [--purge]", result.stdout)

    def test_cmd_launcher_ends_on_the_line_it_runs_from(self):
        """cordee uninstall deletes the .cmd that runs it: cmd must not read a line after it."""
        lines = install.cmd_launcher(CORDEE).split("\r\n")
        for line in lines:
            if "%CORDEE%" in line:
                self.assertTrue(line.endswith(" & exit /b"), line)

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
    def test_uninstall_from_the_cmd_launcher(self):
        (self.home / ".claude").mkdir()
        run(self.repo, "install")
        cmd = self.home / ".local" / "bin" / "cordee.cmd"
        result = subprocess.run([str(cmd), "uninstall"], capture_output=True, text=True, cwd=self.repo,
                                env=helpers.env(self.tmp.name))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("cannot be found", result.stdout + result.stderr)
        self.assertFalse(cmd.exists())
        self.assertFalse(os.path.lexists(self.home / ".claude" / "skills" / "rope"))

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
        for command in ("measure", "record"):
            self.assertIn(f"cordee rope {command}", text)
