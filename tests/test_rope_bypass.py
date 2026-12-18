from cordee import git, journal, workspace
from tests.helpers import RepoTest, commit, run

OFFER = "batches bypassed in a row"


class BypassTest(RepoTest):
    def setUp(self):
        super().setUp()
        commit(self.repo, {"a/b/x.py": "x = 0\n"}, "Start")
        self.ws = workspace.path(git.toplevel(str(self.repo)))

    def measured(self, number):
        (self.repo / "a/b/x.py").write_text(f"x = {number}\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def bypass(self):
        return run(self.repo, "rope", "bypass")

    def bypassed(self, number):
        self.measured(number)
        result = self.bypass()
        self.assertEqual(result.returncode, 0, result.stderr)
        commit(self.repo, {}, f"Change {number}")
        return result.stdout

    def review(self):
        return run(self.repo, "rope", "review").stdout.splitlines()

    def test_measure_tells_how_to_bypass(self):
        self.assertIn("cordee rope bypass", self.measured(1).stdout)

    def test_bypass_journals_the_batch_without_any_answer(self):
        self.measured(1)
        head = git.run("rev-parse", "HEAD", cwd=self.repo).strip()
        result = self.bypass()
        self.assertEqual((result.returncode, result.stdout),
                         (0, "Bypassed, at no cost for the next batch. Commit this one locally.\n"), result.stderr)
        self.assertEqual([(r.zones, r.words) for r in journal.records(self.ws, "bypass")], [(["a/b"], head)])
        self.assertEqual(journal.records(self.ws, "batch", "answer", "skip"), [])
        self.assertFalse((self.ws / "pending.json").exists())

    def test_bypass_without_a_measured_batch(self):
        result = self.bypass()
        self.assertEqual((result.returncode, result.stdout),
                         (1, "No batch measured: run cordee rope measure first.\n"))

    def test_a_bypassed_batch_is_no_skip(self):
        self.bypassed(1)
        self.measured(2)
        self.assertEqual(journal.records(self.ws, "skip"), [])
        self.assertFalse(journal.skipped(self.ws, "a/b"))

    def test_a_bypassed_batch_left_uncommitted_is_not_measured_with_the_next(self):
        self.measured(1)
        self.bypass()
        (self.repo / "a/b/x.py").write_text("x = 2\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual((result.returncode, result.stdout),
                         (1, "Commit the previous batch first, then run cordee rope measure again.\n"))

    def test_a_bypass_pays_for_no_earlier_skip(self):
        journal.append(self.ws, "b1", "skip", ["a/b"], "L1")
        self.bypassed(1)
        self.assertTrue(journal.skipped(self.ws, "a/b"))

    def test_a_tag_after_a_bypass_pays_for_no_earlier_skip(self):
        journal.append(self.ws, "b1", "skip", ["a/b"], "L1")
        self.bypassed(1)
        result = run(self.repo, "rope", "record", "retry-batch", "--", "wrong value")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(journal.skipped(self.ws, "a/b"))

    def test_undeploy_is_offered_at_3_5_then_8_in_a_row(self):
        offered = [number for number in range(1, 10) if OFFER in self.bypassed(number)]
        self.assertEqual(offered, [3, 5, 8])

    def test_the_offer_names_the_command(self):
        self.bypassed(1)
        self.bypassed(2)
        self.assertIn("cordee undeploy", self.bypassed(3))

    def test_an_answered_batch_starts_the_count_again(self):
        self.bypassed(1)
        self.bypassed(2)
        journal.append(self.ws, "b1", "batch", ["a/b"], "L1")
        self.assertNotIn(OFFER, self.bypassed(3))

    def test_review_counts_bypasses_apart(self):
        self.bypassed(1)
        journal.append(self.ws, "b1", "batch", ["a/b"], "L1")
        journal.append(self.ws, "b2", "skip", ["a/b"], "L1")
        lines = self.review()
        self.assertEqual(lines[:4], ["Batches: 3", "Answered: 50% (1 of 2)", "Bypassed: 1", "Skips: 1"])
        self.assertIn("Unroped commits: 0% (0 of 1)", lines)
