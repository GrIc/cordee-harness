import json

from cordee import git, journal, workspace
from cordee.model import Tag
from tests.helpers import RepoTest, run

UNKNOWN = "Tags: retry-batch, tune-harness, unclear-question. Run cordee rope tag <tags> [words]."
RETRY = "Fix the working tree; run cordee rope measure again only if the human asks."
TUNE = Tag.TUNE_HARNESS.advice


class TagSkipTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.ws = workspace.path(git.toplevel(str(self.repo)))

    def graded(self, batch="b9", zones=("a/b",)):
        last = {"batch": batch, "zones": list(zones), "level": "L2", "sealed_at": 1.0, "graded_at": 2.0}
        (self.ws / "last.json").write_text(json.dumps(last))

    def tags(self):
        return [(r.batch, r.zones, r.value, r.words) for r in journal.records(self.ws) if r.kind == "tag"]

    def test_tag_records_and_rejects_unknown(self):
        result = run(self.repo, "rope", "tag", "retry-batch")
        self.assertEqual((result.returncode, result.stdout), (1, "No graded batch: tag after cordee rope check.\n"))
        self.graded()
        result = run(self.repo, "rope", "tag", "nope")
        self.assertEqual((result.returncode, result.stdout), (1, UNKNOWN + "\n"))
        self.assertEqual(self.tags(), [])
        result = run(self.repo, "rope", "tag", "unclear-question", "two", "answers", "fit")
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertEqual(self.tags(), [("b9", ["a/b"], "unclear-question", "two answers fit")])

    def test_retry_message(self):
        self.graded()
        result = run(self.repo, "rope", "tag", "retry-batch", "wrong", "table")
        self.assertEqual((result.returncode, result.stdout), (0, RETRY + "\n"))
        self.assertEqual(self.tags(), [("b9", ["a/b"], "retry-batch", "wrong table")])

    def test_tag_takes_several_tags_as_answer_does(self):
        self.graded()
        result = run(self.repo, "rope", "tag", "retry-batch", "unclear-question", "wrong", "table")
        self.assertEqual((result.returncode, result.stdout), (0, RETRY + "\n"))
        self.assertEqual(run(self.repo, "rope", "tag", "unclear-question", "--", "two", "fit").returncode, 0)
        self.assertEqual(self.tags(), [("b9", ["a/b"], "retry-batch", "wrong table"),
                                       ("b9", ["a/b"], "unclear-question", "wrong table"),
                                       ("b9", ["a/b"], "unclear-question", "two fit")])

    def test_tune_harness_lists_earlier_ones_of_the_zone(self):
        for batch, zone, words in (("b1", "a/b", "one"), ("b2", "c/d", "elsewhere"), ("b3", "a/b", "two"),
                                   ("b4", "a/b", "three"), ("b5", "a/b", "four")):
            journal.append(self.ws, batch, "tag", [zone], "tune-harness", words)
        journal.append(self.ws, "b6", "tag", ["a/b"], "retry-batch", "not this kind")
        self.graded()
        result = run(self.repo, "rope", "tag", "tune-harness", "again")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), ["Earlier tune-harness: two (b3)",
                                                      "Earlier tune-harness: three (b4)",
                                                      "Earlier tune-harness: four (b5)", TUNE])

    def test_tune_harness_alone(self):
        self.graded()
        result = run(self.repo, "rope", "tag", "tune-harness")
        self.assertEqual(result.stdout, TUNE + "\n")

    def test_skip_clears_and_marks_l2(self):
        result = run(self.repo, "rope", "skip")
        self.assertEqual((result.returncode, result.stdout), (1, "No quiz to skip: nothing waits, go on.\n"))
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        (self.ws / "intent.md").write_text("Fix the rounding.\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        batch = json.loads((self.ws / "pending.json").read_text())["batch"]
        for name in ("key", "draft.md"):
            (self.ws / name).write_text("x\n")
        (self.repo / "QUIZ.md").write_text("x\n")
        result = run(self.repo, "rope", "skip")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.repo / "QUIZ.md").exists())
        for name in ("key", "draft.md", "pending.json", "intent.md"):
            self.assertFalse((self.ws / name).exists(), name)
        skips = [(r.batch, r.zones) for r in journal.records(self.ws) if r.kind == "skip"]
        self.assertEqual(skips, [(batch, ["a/b"])])
        (self.repo / "a/b/x.py").write_text("x = 2\n")
        (self.ws / "intent.md").write_text("Fix it again.\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        self.assertEqual(json.loads((self.ws / "pending.json").read_text())["level"], "L2")

    def test_skip_before_the_seal_leaves_a_quiz_of_the_repo(self):
        (self.repo / "QUIZ.md").write_text("theirs\n")
        (self.repo / "x.py").write_text("x = 1\n")
        (self.ws / "intent.md").write_text("Fix the rounding.\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        self.assertEqual(run(self.repo, "rope", "skip").returncode, 0)
        self.assertEqual((self.repo / "QUIZ.md").read_text(), "theirs\n")

    def start(self, *zones):
        result = run(self.repo, "rope", *zones)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.splitlines()

    def test_next_start_relays_retry_batch_once(self):
        self.graded()
        (self.ws / "last-card.md").write_text("What: the secret card\n")
        run(self.repo, "rope", "tag", "retry-batch", "wrong", "table")
        self.assertEqual(self.start(), ["No taut zone.", "retry-batch on the last batch: wrong table", RETRY])
        self.assertEqual(self.start(), ["No taut zone."])

    def test_next_start_relays_tune_harness_with_earlier_ones_of_its_zones(self):
        journal.append(self.ws, "b1", "tag", ["a/b"], "tune-harness", "one")
        journal.append(self.ws, "b2", "tag", ["c/d"], "tune-harness", "elsewhere")
        self.graded()
        run(self.repo, "rope", "tag", "tune-harness", "no", "test", "on", "rounding")
        self.assertEqual(self.start("a/b"), ["Budget: 1 zones, 0 unfamiliar (taut in a/b)", "Taut zones: a/b",
                                             "tune-harness on the last batch: no test on rounding",
                                             "Earlier tune-harness: one (b1)", TUNE])
        self.assertEqual(self.start("a/b")[2:], [])

    def test_next_start_relays_only_new_agent_tags_of_the_last_batch(self):
        journal.append(self.ws, "b1", "tag", ["a/b"], "retry-batch", "older batch")
        self.graded()
        run(self.repo, "rope", "tag", "unclear-question", "two", "fit")
        self.assertEqual(self.start(), ["No taut zone."])
        run(self.repo, "rope", "tag", "retry-batch")
        self.assertEqual(self.start(), ["No taut zone.", "retry-batch on the last batch: no words", RETRY])
        run(self.repo, "rope", "tag", "tune-harness", "late")
        self.assertEqual(self.start(), ["No taut zone.", "tune-harness on the last batch: late", TUNE])
