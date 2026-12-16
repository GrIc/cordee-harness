import tempfile
import unittest
from pathlib import Path

from cordee import journal
from cordee.model import Tension


class JournalTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name)
        self.n = 0

    def answer(self, value, zones=("src",), batch=None):
        self.n += 1
        journal.append(self.ws, batch or f"b{self.n}", "answer", list(zones), value, now=float(self.n))

    def test_taut_start_stays_taut_until_three_right(self):
        self.answer("high:right")
        self.answer("high:right")
        self.assertEqual(journal.tension(self.ws, "src", "taut"), "taut")
        self.answer("high:right")
        self.assertEqual(journal.tension(self.ws, "src", "taut"), "normal")

    def test_wrong_high_makes_taut(self):
        self.answer("high:wrong")
        self.assertEqual(journal.tension(self.ws, "src", "slack"), "taut")

    def test_idk_counts_as_wrong(self):
        self.answer("high:idk")
        self.assertEqual(journal.tension(self.ws, "src", "normal"), "taut")

    def test_retry_or_unclear_cancels_a_wrong_answer(self):
        for tag in ("retry-batch", "unclear-question"):
            with self.subTest(tag=tag):
                journal.append(self.ws, "x", "answer", ["z"], "high:wrong")
                journal.append(self.ws, "x", "tag", ["z"], tag)
                self.assertEqual(journal.tension(self.ws, "z", "normal"), "normal")
                (self.ws / "journal.tsv").unlink()

    def test_tags_cancel_misses_but_not_right_answers(self):
        journal.append(self.ws, "x", "answer", ["z"], "high:right")
        journal.append(self.ws, "x", "answer", ["z"], "dive:idk")
        journal.append(self.ws, "x", "tag", ["z"], "retry-batch")
        self.assertEqual(journal.streak(self.ws, "z"), 1)
        self.assertEqual(journal.dive_rate(self.ws, "z"), 0.2)

    def test_tune_harness_cancels_nothing(self):
        journal.append(self.ws, "x", "answer", ["z"], "high:wrong")
        journal.append(self.ws, "x", "tag", ["z"], "tune-harness")
        self.assertEqual(journal.tension(self.ws, "z", "normal"), "taut")

    def test_three_right_loosen_one_step_up_to_slack(self):
        for _ in range(3):
            self.answer("high:right")
        self.assertEqual(journal.tension(self.ws, "src", "taut"), "normal")
        self.assertEqual(journal.streak(self.ws, "src"), 0)
        for _ in range(3):
            self.answer("high:right")
        self.assertEqual(journal.tension(self.ws, "src", "taut"), "slack")
        for _ in range(4):
            self.answer("high:right")
        self.assertEqual(journal.tension(self.ws, "src", "taut"), "slack")

    def test_streak_counts_right_answers_since_the_last_change(self):
        self.assertEqual(journal.streak(self.ws, "src"), 0)
        self.answer("high:right")
        self.answer("high:right")
        self.assertEqual(journal.streak(self.ws, "src"), 2)
        self.answer("high:wrong")
        self.assertEqual(journal.streak(self.ws, "src"), 0)

    def test_streak_replays_from_the_start_tension(self):
        journal.append(self.ws, "b0", "start", ["src/a"], "-", "src/a=slack")
        for _ in range(4):
            self.answer("high:right", zones=("src/a",))
        self.assertEqual(journal.streak(self.ws, "src/a"), 4)
        self.assertEqual(journal.tension(self.ws, "src/a", journal.started(self.ws, "src/a")), "slack")

    def test_records_apply_to_each_listed_zone(self):
        self.answer("high:wrong", zones=("a", "b"))
        self.assertEqual(journal.tension(self.ws, "a", "normal"), "taut")
        self.assertEqual(journal.tension(self.ws, "b", "normal"), "taut")
        self.assertEqual(journal.tension(self.ws, "c", "normal"), "normal")

    def test_dive_rate_doubles_caps_and_resets(self):
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.2)
        self.answer("dive:wrong")
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.4)
        self.answer("dive:idk")
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.8)
        self.answer("dive:wrong")
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.8)
        self.answer("dive:right")
        self.answer("dive:right")
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.8)
        self.answer("dive:right")
        self.assertEqual(journal.dive_rate(self.ws, "src"), 0.2)

    def test_skip_marks_next_batch(self):
        journal.append(self.ws, "b1", "start", ["src"], "-", "src=normal")
        self.assertFalse(journal.skipped(self.ws, "src"))
        journal.append(self.ws, "b1", "skip", ["src"], "-")
        self.assertTrue(journal.skipped(self.ws, "src"))
        self.assertFalse(journal.skipped(self.ws, "other"))
        journal.append(self.ws, "b2", "batch", ["src"], "L1")
        self.assertFalse(journal.skipped(self.ws, "src"))

    def test_started_reads_start_records(self):
        self.assertIsNone(journal.started(self.ws, "src"))
        journal.append(self.ws, "b1", "start", ["a", "src"], "-", "a=taut,src=normal")
        journal.append(self.ws, "b2", "start", ["src"], "-", "src=slack")
        self.assertEqual(journal.started(self.ws, "src"), "normal")
        self.assertEqual(journal.started(self.ws, "a"), "taut")
        self.assertIsNone(journal.started(self.ws, "zzz"))

    def test_steps_read_back_as_tensions(self):
        journal.append(self.ws, "b1", "start", ["src"], "-", "src=taut")
        self.assertIs(journal.started(self.ws, "src"), Tension.TAUT)
        self.assertIs(journal.tension(self.ws, "src", "normal"), Tension.NORMAL)

    def test_words_are_flattened(self):
        journal.append(self.ws, "b1", "tag", ["src"], "tune-harness", "a\tb\nc", now=5.0)
        line = (self.ws / "journal.tsv").read_text()
        self.assertEqual(line, "v1\t5.0\tb1\ttag\tsrc\ttune-harness\ta b c\n")
        record = journal.records(self.ws)[0]
        self.assertEqual((record.epoch, record.batch, record.kind, record.zones, record.value, record.words),
                         (5.0, "b1", "tag", ["src"], "tune-harness", "a b c"))

    def test_caught_counts_retries(self):
        journal.append(self.ws, "b1", "tag", ["src"], "retry-batch", now=10.0)
        journal.append(self.ws, "b2", "tag", ["src"], "retry-batch", now=20.0)
        journal.append(self.ws, "b3", "tag", ["src"], "unclear-question", now=30.0)
        self.assertEqual(journal.caught(self.ws, 15.0), 1)
        self.assertEqual(journal.caught(self.ws, 0.0), 2)


if __name__ == "__main__":
    unittest.main()
