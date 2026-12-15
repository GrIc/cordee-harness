from cordee import git, journal, workspace
from tests.helpers import RepoTest, run

START = 1000.0


class ReviewTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.ws = workspace.path(git.toplevel(str(self.repo)))

    def batch(self, name, minutes, answers=("high:right",), tags=()):
        journal.append(self.ws, name, "batch", ["a/b"], "L2")
        for answer in answers:
            journal.append(self.ws, name, "answer", ["a/b"], answer)
        for tag in tags:
            journal.append(self.ws, name, "tag", ["a/b"], tag)
        with open(self.ws / "times.tsv", "a") as handle:
            handle.write(f"{name}\t{START}\t{START + minutes * 60}\n")

    def test_review_numbers(self):
        journal.append(self.ws, "old", "start", ["a/b"], "", "a/b=normal")
        self.batch("b1", 1, ("high:wrong", "dive:right"), ("retry-batch",))
        self.batch("b2", 2, ("high:wrong", "dive:right"))
        self.batch("b3", 45, ("high:idk", "dive:right"), ("unclear-question",))
        self.batch("b4", 3, ("high:right", "dive:right"), ("unclear-question",))
        journal.append(self.ws, "b5", "skip", ["a/b"], "L2")
        result = run(self.repo, "rope", "review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Batches: 5",
            "Answered: 80% (4 of 5)",
            "Skips: 1",
            "Caught by retry-batch: 1",
            "Unclear questions: 25% (2 of 8)",
            "Moves to taut: 1",
            "Median quiz time: 2 min 00 s, 1 left out (over 30 min)",
            "Token share: read it in /usage.",
        ])

    def test_review_keeps_the_last_30_batches(self):
        for number in range(32):
            self.batch(f"b{number}", 1)
        result = run(self.repo, "rope", "review")
        self.assertIn("Batches: 30", result.stdout.splitlines())

    def test_review_without_history(self):
        result = run(self.repo, "rope", "review")
        self.assertEqual(result.stdout.splitlines()[:2], ["Batches: 0", "Answered: none"])
        self.assertEqual(result.stdout.splitlines()[-1], "Token share: read it in /usage.")
