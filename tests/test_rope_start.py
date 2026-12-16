from cordee import git, journal, rope, workspace
from tests.helpers import RepoTest, commit, run


class RopeStartTest(RepoTest):
    def ws(self):
        return workspace.path(git.toplevel(str(self.repo)))

    def test_start_prints_budget_for_strictest_zone(self):
        commit(self.repo, {"a/b/x.py": "x = 1\n"})
        result = run(self.repo, "rope", "a/b", "c/d")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Budget: 1 zones, 0 unfamiliar (taut in c/d)")

    def test_start_budget_follows_journal(self):
        commit(self.repo, {"a/b/x.py": "x = 1\n", "c/d/y.py": "y = 1\n"})
        journal.append(self.ws(), "b1", "start", ["a/b"], "x", "a/b=slack")
        result = run(self.repo, "rope", "a/b")
        self.assertEqual(result.stdout.strip(), "Budget: 4 zones, 1 unfamiliar (slack in a/b)")

    def test_start_lists_taut_zones(self):
        self.assertEqual(run(self.repo, "rope").stdout.strip(), "No taut zone.")
        ws = self.ws()
        journal.append(ws, "b1", "start", ["a/b", "c/d"], "x", "a/b=taut,c/d=slack")
        journal.append(ws, "b1", "start", ["e/f"], "x", "e/f=taut")
        self.assertEqual(run(self.repo, "rope").stdout.strip(), "Taut zones: a/b, e/f")

    def test_start_stops_on_pending_quiz(self):
        (self.ws() / "quiz.md").write_text("q\n")
        result = run(self.repo, "rope", "a/b")
        self.assertEqual(result.returncode, 2)
        self.assertIn("A quiz waits for the human: ask them to run cordee rope answer in their own terminal, or "
                      "cordee rope skip. Do nothing else.", result.stdout)
        (self.ws() / "quiz.md").unlink()
        (self.ws() / "draft.md").write_text("d\n")
        self.assertEqual(run(self.repo, "rope").returncode, 2)

    def test_intent_reads_stdin(self):
        result = run(self.repo, "rope", "intent", input="Fix the rounding.\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.ws() / "intent.md").read_text(), "Fix the rounding.\n")

    def test_intent_reads_its_arguments(self):
        result = run(self.repo, "rope", "intent", "Fix the", "rounding.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.ws() / "intent.md").read_text(), "Fix the rounding.\n")

    def test_intent_waits_for_the_pending_quiz(self):
        (self.ws() / "intent.md").write_text("Fix the rounding.\n")
        for name in ("quiz.md", "draft.md"):
            (self.ws() / name).write_text("q\n")
            result = run(self.repo, "rope", "intent", "Add a currency.")
            self.assertEqual((result.returncode, result.stdout), (2, rope.PENDING + "\n"), name)
            self.assertEqual((self.ws() / "intent.md").read_text(), "Fix the rounding.\n")
            (self.ws() / name).unlink()

    def test_context_dive_when_skipped(self):
        commit(self.repo, {"a/b/x.py": "x = 1\n"})
        ws, cfg = self.ws(), workspace.config(self.ws())

        class Never:
            def random(self):
                return 1.0

        class Always:
            def random(self):
                return 0.0

        top = git.toplevel(str(self.repo))
        self.assertFalse(rope.context(top, ws, ["a/b"], cfg, Never()).dive)
        self.assertTrue(rope.context(top, ws, ["a/b"], cfg, Always()).dive)
        journal.append(ws, "b1", "skip", ["a/b"], "")
        self.assertTrue(rope.context(top, ws, ["a/b"], cfg, Never()).dive)
