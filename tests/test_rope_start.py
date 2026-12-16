from cordee import git, journal, rope, workspace
from tests.helpers import RepoTest, commit, run


class RopeStartTest(RepoTest):
    def ws(self):
        return workspace.path(git.toplevel(str(self.repo)))

    def test_start_prints_budget_for_strictest_zone(self):
        commit(self.repo, {"a/b/x.py": "x = 1\n"})
        result = run(self.repo, "rope", "a/b", "c/d")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Budget: 1 zones, 0 unfamiliar (taut in c/d)\nTaut zones: c/d")

    def test_start_budget_follows_journal(self):
        commit(self.repo, {"a/b/x.py": "x = 1\n", "c/d/y.py": "y = 1\n"})
        journal.append(self.ws(), "b1", "start", ["a/b"], "x", "a/b=slack")
        result = run(self.repo, "rope", "a/b")
        self.assertEqual(result.stdout.strip(), "Budget: 4 zones, 1 unfamiliar (slack in a/b)\nNo taut zone.")

    def test_start_gives_each_path_its_zone(self):
        commit(self.repo, {"src/billing/inv.py": "x = 1\n", "src/billing/sub/tax.py": "y = 1\n"})
        normal = "Budget: 2 zones, 1 unfamiliar (normal in src/billing)\nNo taut zone."
        for arg in ("src/billing", "src/billing/", "./src/billing", "src\\billing\\", "src/billing/inv.py",
                    "src/billing/sub/"):
            result = run(self.repo, "rope", arg)
            self.assertEqual((result.returncode, result.stdout.strip()), (0, normal), arg)
        (self.ws() / "config.yml").write_text("zone-depth: 1\n")
        result = run(self.repo, "rope", "src/billing/inv.py")
        self.assertEqual(result.stdout.strip(), "Budget: 2 zones, 1 unfamiliar (normal in src)\nNo taut zone.")

    def test_start_takes_a_zone_still_to_create_written_as_a_path(self):
        result = run(self.repo, "rope", "src/export/")
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (0, "Budget: 1 zones, 0 unfamiliar (taut in src/export)\nTaut zones: src/export"))

    def test_start_refuses_a_word_that_is_no_path(self):
        commit(self.repo, {"src/billing/inv.py": "x = 1\n"})
        for args in (["mesure"], ["help"], ["src/billing", "chek"], ["../elsewhere/"], [".."]):
            result = run(self.repo, "rope", *args)
            self.assertEqual(result.returncode, 1, args)
            self.assertIn(f"Not a path in the repo: {args[-1]}.", result.stdout)
            self.assertIn("Commands: intent, measure, seal, check, answer, tag, skip, diff, review.", result.stdout)
            self.assertNotIn("Budget", result.stdout)
        self.assertEqual(run(self.repo, "rope", "src").returncode, 0)

    def test_start_counts_tests_and_docs_only_without_code(self):
        commit(self.repo, {"src/billing/inv.py": "x = 1\n", "tests/test_inv.py": "t = 1\n", "docs/a.md": "a\n"})
        result = run(self.repo, "rope", "src/billing", "tests", "docs/a.md")
        self.assertEqual(result.stdout.strip(), "Budget: 2 zones, 1 unfamiliar (normal in src/billing)\nNo taut zone.")
        result = run(self.repo, "rope", "tests/")
        self.assertEqual(result.stdout.strip(), "Budget: 1 zones, 0 unfamiliar (taut in tests)\nTaut zones: tests")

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
