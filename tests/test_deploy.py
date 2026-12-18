from cordee import git, journal, workspace
from tests.helpers import RepoTest, commit, run
from tests.helpers import git as run_git

OFF = "Cordee is off in this repo"


class DeployTest(RepoTest):
    def ws(self, repo=None):
        return workspace.path(git.toplevel(str(repo or self.repo)))

    def batch(self, repo):
        (repo / "a" / "b").mkdir(parents=True, exist_ok=True)
        (repo / "a" / "b" / "x.py").write_text("".join(f"x{n} = {n}\n" for n in range(60)))

    def test_undeploy_turns_the_rope_off_in_this_repo_only(self):
        other = self.repo.parent / "other"
        run_git(self.repo, "init", "-q", str(other))
        result = run(self.repo, "undeploy")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.batch(self.repo)
        for command in ([], ["measure"], ["record", "right"], ["bypass"], ["review"]):
            result = run(self.repo, "rope", *command)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(result.stdout.startswith(OFF), command)
            self.assertEqual(len(result.stdout.splitlines()), 1, command)
        self.batch(other)
        self.assertIn("Questions:", run(other, "rope", "measure").stdout)

    def test_undeploy_holds_in_every_worktree(self):
        commit(self.repo, {"x.py": "x = 1\n"})
        before, after = self.repo.parent / "before", self.repo.parent / "after"
        run_git(self.repo, "worktree", "add", "-q", str(before))
        run(before, "undeploy")
        run_git(self.repo, "worktree", "add", "-q", str(after))
        for place in (self.repo, before, after):
            self.assertIn(OFF, run(place, "rope").stdout)
        run(after, "deploy")
        self.assertNotIn(OFF, run(self.repo, "rope").stdout)

    def test_undeploy_keeps_the_journal_and_the_repo_clean(self):
        journal.append(self.ws(), "b1", "skip", ["a/b"], "L1")
        result = run(self.repo, "undeploy")
        self.assertIn(str(self.ws()), result.stdout)
        self.assertEqual(len(journal.records(self.ws())), 1)
        self.assertEqual([path.name for path in self.repo.iterdir()], [".git"])

    def test_undeploy_holds_once_the_journal_is_deleted(self):
        run(self.repo, "undeploy")
        folder = self.ws()
        folder.rmdir()
        self.assertIn(OFF, run(self.repo, "rope").stdout)
        self.assertFalse(folder.exists())

    def test_undeploy_twice_then_deploy_turns_it_back_on(self):
        run(self.repo, "undeploy")
        self.assertEqual(run(self.repo, "undeploy").returncode, 0)
        result = run(self.repo, "deploy")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Cordee is on in", result.stdout)
        self.assertEqual(run(self.repo, "rope").stdout, "No taut zone.\n")
        self.assertEqual(run(self.repo, "deploy").returncode, 0)

    def test_install_in_a_repo_deploys_it(self):
        run(self.repo, "undeploy")
        out = self.repo.parent / "out"
        out.mkdir()
        run(out, "install")
        self.assertIn(OFF, run(self.repo, "rope").stdout)
        result = run(self.repo, "install")
        self.assertIn(f"Cordee is on in {git.toplevel(str(self.repo))}.", result.stdout)
        self.assertNotIn(OFF, run(self.repo, "rope").stdout)

    def test_undeploy_takes_the_path_of_a_repo(self):
        out = self.repo.parent / "out"
        out.mkdir()
        (self.repo / "a").mkdir()
        result = run(out, "undeploy", str(self.repo / "a"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(OFF, run(self.repo, "rope").stdout)
        run(out, "deploy", str(self.repo))
        self.assertNotIn(OFF, run(self.repo, "rope").stdout)

    def test_a_batch_measured_before_leaving_is_no_skip_on_return(self):
        self.batch(self.repo)
        self.assertIn("Questions:", run(self.repo, "rope", "measure").stdout)
        run(self.repo, "undeploy")
        commit(self.repo, {"y.py": "y = 1\n"})
        run(self.repo, "deploy")
        run(self.repo, "rope", "measure")
        self.assertEqual(journal.records(self.ws(), "skip"), [])

    def test_undeploy_out_of_a_repo_asks_for_its_path(self):
        out = self.repo.parent / "out"
        out.mkdir()
        for args in ([], [str(out)], [str(out / "missing")]):
            result = run(out, "undeploy", *args)
            self.assertEqual(result.returncode, 1, args)
            self.assertIn("Not in a git repo", result.stdout)
            self.assertIn("pass the path of the repo", result.stdout)
        self.assertFalse((workspace.home() / "off.txt").exists())
