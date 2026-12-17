import json

from cordee import git, journal, workspace
from cordee.model import Tag
from tests.helpers import RepoTest, commit, run


class RecordTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.ws = workspace.path(git.toplevel(str(self.repo)))
        commit(self.repo, {"a/b/x.py": "x = 1\n"})

    def measured(self, questions=2, zones=("a/b",), batch="b9"):
        """What measure leaves for a batch with its questions, the dives on a/b/x.py."""
        pending = {"batch": batch, "level": "L2", "zones": list(zones), "questions": questions,
                   "dives": ["a/b/x.py:1-1"] * (questions - 1), "kept": False, "measured_at": 1.0,
                   "files": ["a/b/x.py"], "head": "0"}
        (self.ws / "pending.json").write_text(json.dumps(pending))
        if not journal.starts(self.ws):
            journal.append(self.ws, batch, "start", zones, "", ",".join(f"{zone}=normal" for zone in zones))

    def record(self, *args):
        return run(self.repo, "rope", "record", *args)

    def lines(self, *kinds):
        return [(r.batch, r.zones, r.value, r.words) for r in journal.records(self.ws, *kinds)]

    def test_record_journals_each_answer(self):
        self.measured(zones=("a/b", "c"))
        result = self.record("right", "idk")
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        self.assertEqual(self.lines("batch"), [("b9", ["a/b", "c"], "L2", "0")])
        self.assertEqual(self.lines("answer"), [("b9", ["a/b", "c"], "high:right", ""),
                                                ("b9", ["a/b"], "dive:idk", "")])
        self.assertFalse((self.ws / "pending.json").exists())
        self.assertEqual(json.loads((self.ws / "last.json").read_text())["batch"], "b9")

    def test_record_times_the_quiz(self):
        self.measured()
        self.record("right", "right")
        batch, start, end = (self.ws / "times.tsv").read_text().strip().split("\t")
        self.assertEqual((batch, start), ("b9", "1.0"))
        self.assertGreater(float(end), 1.0)

    def test_a_missed_high_question_tightens_the_zone(self):
        self.measured()
        result = self.record("wrong", "right")
        self.assertEqual(result.stdout, "a/b is now taut, unless you tag the batch retry-batch or unclear-question.\n")

    def test_tags_come_with_the_answers_and_cancel_the_miss(self):
        self.measured()
        result = self.record("wrong", "right", "retry-batch", "unclear-question", "--", "wrong table,", "two fit")
        self.assertEqual(result.stdout.splitlines(), [Tag.RETRY_BATCH.advice, "Agent errors caught this month: 1."])
        self.assertEqual(self.lines("tag"), [("b9", ["a/b"], "retry-batch", "wrong table, two fit"),
                                             ("b9", ["a/b"], "unclear-question", "wrong table, two fit")])

    def test_a_tag_alone_goes_to_the_last_batch(self):
        self.measured()
        self.record("wrong", "right")
        result = self.record("unclear-question", "--", "two answers fit")
        self.assertEqual((result.returncode, result.stdout), (0, "a/b is now normal.\n"), result.stderr)
        self.assertEqual(self.lines("tag"), [("b9", ["a/b"], "unclear-question", "two answers fit")])
        self.assertEqual(len(self.lines("batch")), 1)

    def test_tune_harness_lists_the_last_three_of_the_zone(self):
        for batch, zone, words in (("b1", "a/b", "one"), ("b2", "c/d", "elsewhere"), ("b3", "a/b", "two"),
                                   ("b4", "a/b", "three"), ("b5", "a/b", "four")):
            journal.append(self.ws, batch, "tag", [zone], "tune-harness", words)
        journal.append(self.ws, "b6", "tag", ["a/b"], "retry-batch", "not this kind")
        self.measured()
        result = self.record("right", "right", "tune-harness", "--", "again")
        self.assertEqual(result.stdout.splitlines()[:4], ["Earlier tune-harness: two (b3)",
                                                          "Earlier tune-harness: three (b4)",
                                                          "Earlier tune-harness: four (b5)", Tag.TUNE_HARNESS.advice])

    def test_record_refuses_what_does_not_fit(self):
        self.measured()
        for args in ([], ["right"], ["right", "right", "right"], ["right", "rigth"], ["right", "right", "nope"],
                     ["unclear-question"], ["right", "right", "--", "words without a tag"]):
            result = self.record(*args)
            self.assertEqual(result.returncode, 1, args)
            self.assertIn("cordee rope record <2 x right, wrong or idk> [tags] [-- the human's words]", result.stdout)
            self.assertIn("Tags: retry-batch, tune-harness, unclear-question.", result.stdout)
        self.assertEqual(self.lines("batch", "answer", "tag"), [])
        self.assertTrue((self.ws / "pending.json").exists())

    def test_record_without_a_measured_batch(self):
        for args in (["right"], ["retry-batch"]):
            result = self.record(*args)
            self.assertEqual((result.returncode, result.stdout),
                             (1, "No batch measured: run cordee rope measure first.\n"), args)
        self.measured()
        self.record("right", "right")
        self.assertEqual(self.record("right", "right").returncode, 1)
        self.assertEqual(len(self.lines("batch")), 1)

    def test_a_batch_committed_before_its_record_still_counts(self):
        (self.repo / "a/b/x.py").write_text("x = 2\n")
        self.assertEqual(run(self.repo, "rope", "measure", "--keep").returncode, 0)
        questions = json.loads((self.ws / "pending.json").read_text())["questions"]
        commit(self.repo, {})
        self.assertEqual(self.record(*["right"] * questions).returncode, 0)
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        self.assertEqual((len(self.lines("batch")), self.lines("skip")), (1, []))
