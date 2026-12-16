import unittest

from cordee.model import Level, Outcome, Tag, Tension


class ModelTest(unittest.TestCase):
    def test_members_read_and_print_as_their_words(self):
        self.assertIs(Tension("taut"), Tension.TAUT)
        self.assertEqual(Level.L1, "L1")
        self.assertEqual(f"{Level.L1} {Tension.TAUT}", "L1 taut")
        self.assertEqual(",".join(Tag), "retry-batch,tune-harness,unclear-question")

    def test_strictest(self):
        self.assertIs(Tension.strictest([Tension.SLACK, Tension.TAUT, Tension.NORMAL]), Tension.TAUT)
        self.assertIs(Tension.strictest([Tension.SLACK, Tension.NORMAL]), Tension.NORMAL)

    def test_looser_stops_at_slack(self):
        self.assertEqual([step.looser for step in Tension], [Tension.SLACK, Tension.SLACK, Tension.NORMAL])

    def test_third_right_answer_loosens_one_step(self):
        self.assertEqual(Tension.TAUT.graded(True, 1), (Tension.TAUT, 2))
        self.assertEqual(Tension.TAUT.graded(True, 2), (Tension.NORMAL, 0))
        self.assertEqual(Tension.SLACK.graded(True, 2), (Tension.SLACK, 3))

    def test_a_miss_goes_to_taut(self):
        self.assertEqual([step.graded(False, 2) for step in Tension], [(Tension.TAUT, 0)] * 3)

    def test_each_member_carries_its_behavior(self):
        self.assertEqual([lvl.questions for lvl in Level], [0, 1, 2])
        self.assertEqual([(step.max_zones, step.max_unfamiliar) for step in Tension], [(4, 1), (2, 1), (1, 0)])
        self.assertEqual([tag for tag in Tag if tag.cancels], [Tag.RETRY_BATCH, Tag.UNCLEAR_QUESTION])
        self.assertEqual([tag for tag in Tag if tag.advice], [Tag.RETRY_BATCH, Tag.TUNE_HARNESS])
        self.assertEqual(Outcome.IDK.says, "I don't know")


if __name__ == "__main__":
    unittest.main()
