import os
import shutil
import subprocess
import unittest
from pathlib import Path

from cordee import diff, zones
from cordee.workspace import Config
from tests.helpers import RepoTest, commit
from tests.helpers import git as run_git


class ZonesTest(RepoTest):
    def test_zone_of(self):
        self.assertEqual(zones.zone_of("src/billing/a/b.py", 2), "src/billing")
        self.assertEqual(zones.zone_of("README.md", 2), ".")
        self.assertEqual(zones.zone_of("src/x.py", 2), "src")
        self.assertEqual(zones.zone_of("src/billing/a/b.py", 3), "src/billing/a")

    def test_of_change(self):
        commit(self.repo, {"README.md": "hi\n"})
        for path in ("src/billing/a.py", "src/billing/b.py", "lib/c.py", "d.py"):
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text("x = 1\n")
        self.assertEqual(zones.of_change(diff.measure(str(self.repo)), Config()), [".", "lib", "src/billing"])

    def test_of_change_leaves_out_zones_without_code(self):
        commit(self.repo, {"README.md": "hi\n"})
        for path in ("src/billing/inv.py", "src/billing/test_inv.py", "tests/test_inv.py", "docs/inv.md"):
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text("x = 1\n")
        self.assertEqual(zones.of_change(diff.measure(str(self.repo)), Config()), ["src/billing"])

    def test_of_change_without_code_keeps_every_zone(self):
        commit(self.repo, {"README.md": "hi\n"})
        for path in ("tests/test_inv.py", "docs/inv.md"):
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text("x = 1\n")
        self.assertEqual(zones.of_change(diff.measure(str(self.repo)), Config()), ["docs", "tests"])

    def test_of_change_keeps_zones_of_sensitive_docs(self):
        commit(self.repo, {"README.md": "hi\n"})
        for path in ("src/billing/inv.py", "AGENTS.md", ".claude/skills/rope/SKILL.md", "docs/inv.md"):
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text("x = 1\n")
        self.assertEqual(zones.of_change(diff.measure(str(self.repo)), Config()),
                         [".", ".claude/skills", "src/billing"])

    def test_familiar_after_own_commit(self):
        top, cfg = str(self.repo), Config()
        self.assertFalse(zones.familiar(top, "src/billing", "dev@example.com", cfg))
        run_git(self.repo, "-c", "user.email=other@example.com", "commit", "-q", "--allow-empty", "-m", "start")
        (self.repo / "src/billing").mkdir(parents=True)
        (self.repo / "src/billing/a.py").write_text("x = 1\n")
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "-c", "user.email=other@example.com", "commit", "-q", "-m", "theirs")
        self.assertFalse(zones.familiar(top, "src/billing", "dev@example.com", cfg))
        commit(self.repo, {"src/billing/a.py": "x = 2\n"})
        self.assertTrue(zones.familiar(top, "src/billing", "DEV@example.com", cfg))
        self.assertFalse(zones.familiar(top, "src", "dev@example.com", cfg))

    def test_familiar_only_with_the_same_email(self):
        commit(self.repo, {"README.md": "hi\n"})
        (self.repo / "src/billing").mkdir(parents=True)
        for email in ("olddev@example.com", "dev@example-com", "dev@example.com.au"):
            (self.repo / "src/billing/a.py").write_text(email)
            run_git(self.repo, "add", "-A")
            run_git(self.repo, "-c", f"user.email={email}", "commit", "-q", "-m", "theirs")
        self.assertFalse(zones.familiar(str(self.repo), "src/billing", "dev@example.com", Config()))
        run_git(self.repo, "-c", "user.email=a+b@example.com", "commit", "-q", "--allow-empty", "-m", "x")
        (self.repo / "src/billing/a.py").write_text("mine")
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "-c", "user.email=A+b@Example.com", "commit", "-q", "-m", "mine")
        self.assertTrue(zones.familiar(str(self.repo), "src/billing", "a+b@example.com", Config()))

    def test_doc_commit_does_not_make_familiar(self):
        commit(self.repo, {"src/billing/README.md": "hi\n", "src/billing/test_a.py": "x = 1\n"})
        self.assertFalse(zones.familiar(str(self.repo), "src/billing", "dev@example.com", Config()))

    def test_sensitive_doc_commit_makes_familiar(self):
        commit(self.repo, {".claude/skills/rope/SKILL.md": "hi\n"})
        self.assertTrue(zones.familiar(str(self.repo), ".claude/skills", "dev@example.com", Config()))

    def test_root_zone(self):
        commit(self.repo, {"src/a.py": "x = 1\n"})
        self.assertFalse(zones.familiar(str(self.repo), ".", "dev@example.com", Config()))
        commit(self.repo, {"setup.py": "x = 1\n"})
        self.assertTrue(zones.familiar(str(self.repo), ".", "dev@example.com", Config()))

    @unittest.skipUnless(shutil.which("gpg"), "needs gpg")
    def test_signature_lines_are_not_files(self):
        commit(self.repo, {"src/a.py": "x = 1\n"})
        (self.repo / "b.py").write_text("x = 1\n")
        run_git(self.repo, "add", "b.py")
        tree, parent = run_git(self.repo, "write-tree").strip(), run_git(self.repo, "rev-parse", "HEAD").strip()
        signed = (f"tree {tree}\nparent {parent}\nauthor Other <other@example.com> 1700000000 +0000\n"
                  "committer Other <other@example.com> 1700000000 +0000\n"
                  "gpgsig -----BEGIN PGP SIGNATURE-----\n \n abc\n -----END PGP SIGNATURE-----\n\ntheirs\n")
        sha = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=self.repo, input=signed,
                             capture_output=True, text=True, check=True).stdout.strip()
        run_git(self.repo, "reset", "-q", sha)
        commit(self.repo, {"README.md": "hi\n"})
        run_git(self.repo, "config", "log.showSignature", "true")
        # gpg on Windows keeps its keys under APPDATA, outside the test's home.
        os.environ["GNUPGHOME"] = str(Path(self.tmp.name) / "gnupg")
        self.assertFalse(zones.familiar(str(self.repo), ".", "dev@example.com", Config()))
