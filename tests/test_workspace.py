import os
from pathlib import Path

from cordee import git, workspace
from tests.helpers import RepoTest, commit
from tests.helpers import git as run_git


class WorkspaceTest(RepoTest):
    def test_slug_is_stable_and_per_toplevel(self):
        top = git.toplevel(cwd=str(self.repo))
        self.assertEqual(workspace.slug(top), workspace.slug(top))
        self.assertTrue(workspace.slug(top).startswith("repo-"))
        commit(self.repo, {"a.py": "x = 1\n"})
        run_git(self.repo, "worktree", "add", "-q", str(self.repo.parent / "other"))
        other = git.toplevel(cwd=str(self.repo.parent / "other"))
        self.assertNotEqual(workspace.slug(top), workspace.slug(other))

    def test_home_follows_cordee_home(self):
        self.assertEqual(workspace.home(), Path(os.environ["CORDEE_HOME"]))
        ws = workspace.path(git.toplevel(cwd=str(self.repo)))
        self.assertTrue(ws.is_dir())
        self.assertEqual(ws.parent, workspace.home() / "workspaces")

    def test_config_defaults(self):
        cfg = workspace.config(workspace.path(git.toplevel(cwd=str(self.repo))))
        self.assertEqual((cfg.zone_depth, cfg.sensitive, cfg.docs), (2, [], []))

    def test_config_reads_lists(self):
        ws = workspace.path(git.toplevel(cwd=str(self.repo)))
        (ws / "config.yml").write_text("zone-depth: 3  # deeper\nsensitive:\n  - src/auth/\n  - /secret/\n")
        cfg = workspace.config(ws)
        self.assertEqual((cfg.zone_depth, cfg.sensitive, cfg.docs), (3, ["src/auth/", "/secret/"], []))

    def test_user_email(self):
        os.chdir(self.repo)
        self.addCleanup(os.chdir, Path(__file__).resolve().parent.parent)
        self.assertEqual(git.user_email(), "dev@example.com")

    def test_config_refuses_bad_entries(self):
        ws = workspace.path(git.toplevel(cwd=str(self.repo)))
        for text, says in (("zone-depth: two\n", "whole number"), ("sensitive: [a, b]\n", "one entry per line"),
                           ("docs:\n  - /(/\n", "does not compile")):
            (ws / "config.yml").write_text(text)
            with self.assertRaises(SystemExit) as stop:
                workspace.config(ws)
            self.assertIn(says, str(stop.exception.code))
