import tempfile
import unittest
from pathlib import Path

from cordee import journal, progress
from cordee.model import Tension


class ProgressTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name)
        self.n = 0

    def right(self, zone, times):
        for _ in range(times):
            self.n += 1
            journal.append(self.ws, f"b{self.n}", "answer", [zone], "high:right", now=float(self.n))

    def starts(self, zone, step, others=0):
        """Repo with `others` more zones at slack, plus the zone itself at `step`."""
        steps = {zone: step, **{f"other{i}": "slack" for i in range(others)}}
        journal.append(self.ws, "s", "start", list(steps), "", ",".join(f"{z}={s}" for z, s in steps.items()))
        return steps

    def test_header_normal_two_of_three(self):
        starts = self.starts("src/billing", "normal", others=4)
        starts.update({"late0": "taut", "late1": "taut"})
        self.right("src/billing", 2)
        self.assertEqual(progress.header(self.ws, ["src/billing"], starts),
                         "Zone src/billing: normal [##-] (2/3 before slack, budget 4 zones) | Repo: 4/7 zones at slack")

    def test_header_repo_count(self):
        starts = self.starts("src/billing", "normal", others=4)
        starts.update({"a": "normal", "b": "normal", "c": "taut"})
        self.right("src/billing", 2)
        self.assertTrue(progress.header(self.ws, ["src/billing"], starts).endswith("Repo: 4/8 zones at slack"))

    def test_header_slack(self):
        starts = self.starts("src/x", "slack")
        self.assertEqual(progress.header(self.ws, ["src/x"], starts),
                         "Zone src/x: slack [###] (top step) | Repo: 1/1 zones at slack")

    def test_header_taut(self):
        starts = self.starts("src/x", "taut")
        self.assertEqual(progress.header(self.ws, ["src/x"], starts),
                         "Zone src/x: taut [---] (0/3 before normal, budget 2 zones) | Repo: 0/1 zones at slack")

    def test_header_shows_the_strictest_zone(self):
        starts = {"a": "slack", "b": "taut", "c": "taut"}
        journal.append(self.ws, "s", "start", list(starts), "", "a=slack,b=taut,c=taut")
        self.assertTrue(progress.header(self.ws, ["a", "b", "c"], starts).startswith("Zone b: taut"))

    def test_after_lines(self):
        before = {"src/billing": Tension.NORMAL, "src/api": Tension.NORMAL, "src/db": Tension.TAUT}
        after = {"src/billing": Tension.SLACK, "src/api": Tension.NORMAL, "src/db": Tension.NORMAL}
        self.assertEqual(progress.after(before, after, 2),
                         ["src/billing is now slack.", "src/db is now normal.", "Agent errors caught this month: 2."])

    def test_a_move_to_taut_says_which_tags_cancel_it(self):
        self.assertEqual(progress.after({"a": Tension.NORMAL}, {"a": Tension.TAUT}, 0),
                         ["a is now taut, unless you tag the batch retry-batch or unclear-question."])

    def test_after_nothing_to_say(self):
        self.assertEqual(progress.after({"a": Tension.NORMAL}, {"a": Tension.NORMAL}, 0), [])
