import json
import random

from cordee import diff, git, journal, level, quiz, rope, workspace
from cordee.diff import Change, Hunk
from tests.helpers import RepoTest, commit, git as run_git, run


def change(hunks, binary=()):
    files = sorted({hunk.path for hunk in hunks} | set(binary))
    return Change(files, list(hunks), {}, 0, False, False, list(binary))


def context(zones, familiar=True, tension="normal"):
    return level.Context({zone: tension for zone in zones}, {zone: familiar for zone in zones}, [], False, False)


class MeasureTest(RepoTest):
    def setUp(self):
        super().setUp()
        (self.ws() / "intent.md").write_text("Fix the rounding.\n")

    def ws(self):
        return workspace.path(git.toplevel(str(self.repo)))

    def pending(self):
        return json.loads((self.ws() / "pending.json").read_text())

    def test_measure_l0_is_silent(self):
        (self.repo / "README.md").write_text("hello\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        self.assertFalse((self.ws() / "pending.json").exists())
        self.assertEqual(journal.records(self.ws()), [])
        self.assertFalse((self.ws() / "intent.md").exists())

    def test_measure_at_l0_drops_an_earlier_measure(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        (self.repo / "a/b/x.py").unlink()
        (self.repo / "README.md").write_text("hello\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        self.assertFalse((self.ws() / "pending.json").exists())
        self.assertEqual([r.kind for r in journal.records(self.ws())], ["start"])

    def test_a_batch_committed_without_its_quiz_counts_as_skipped(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        batch = self.pending()["batch"]
        commit(self.repo, {})
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        self.assertFalse((self.ws() / "pending.json").exists())
        self.assertEqual([(r.batch, r.zones) for r in journal.records(self.ws()) if r.kind == "skip"],
                         [(batch, ["a/b"])])
        self.assertIn("Skips: 1", run(self.repo, "rope", "review").stdout.splitlines())

    def test_measuring_again_draws_the_same_dive(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("".join(f"x{n} = 0\n" for n in range(30)))
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "-c", "user.email=other@example.com", "commit", "-q", "-m", "theirs")
        (self.repo / "a/b/x.py").write_text("".join(f"x{n} = {n % 2}\n" for n in range(30)))
        dives = set()
        for _ in range(5):
            self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
            dives.add(tuple(self.pending()["dives"]))
        self.assertEqual(len(dives), 1, dives)
        self.assertEqual(run_git(self.repo, "status", "--porcelain"), " M a/b/x.py\n")

    def test_measure_asks_for_the_intent(self):
        (self.ws() / "intent.md").unlink()
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual((result.returncode, result.stdout),
                         (1, "No intent: run cordee rope intent '<intent>', then cordee rope measure --keep again.\n"),
                         result.stderr)
        self.assertFalse((self.ws() / "pending.json").exists())
        self.assertEqual(journal.records(self.ws()), [])

    def test_measure_stops_on_pending_quiz_or_draft(self):
        (self.repo / "a.py").write_text("x = 1\n")
        for name in ("key", "draft.md"):
            (self.ws() / name).write_text("q\n")
            result = run(self.repo, "rope", "measure")
            self.assertEqual(result.returncode, 2, name)
            self.assertIn(rope.PENDING, result.stdout)
            (self.ws() / name).unlink()

    def test_measure_empty_change_is_silent(self):
        result = run(self.repo, "rope", "measure")
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)

    def test_measure_over_budget_exit_3(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "c/d").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        (self.repo / "c/d/y.py").write_text("y = 1\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("2 zones touched, 1 at most at taut", result.stdout)
        self.assertIn("Propose a split, or run cordee rope measure --keep if the human keeps the batch.", result.stdout)
        self.assertFalse((self.ws() / "pending.json").exists())
        kept = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(kept.returncode, 0, kept.stderr)
        self.assertTrue(self.pending()["kept"])
        self.assertEqual((self.pending()["level"], self.pending()["questions"]), ("L2", 3))

    def test_measure_freezes_start_of_new_zone(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        self.assertEqual(run(self.repo, "rope", "measure").returncode, 0)
        journal.append(self.ws(), "b1", "skip", ["a/b"], "")
        commit(self.repo, {})
        (self.repo / "a/b/x.py").write_text("x = 2\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual(result.returncode, 0, result.stderr)
        top = git.toplevel(str(self.repo))
        self.assertEqual(rope.tension_of(top, self.ws(), "a/b", workspace.config(self.ws())), "taut")
        starts = [r for r in journal.records(self.ws()) if r.kind == "start"]
        self.assertEqual([r.words for r in starts], ["a/b=taut"])
        self.assertEqual(self.pending()["level"], "L2")

    def test_code_with_its_tests_and_docs_stays_in_budget(self):
        commit(self.repo, {"src/billing/inv.py": "x = 1\n", "tests/test_inv.py": "x = 1\n", "docs/inv.md": "x\n"})
        commit(self.repo, {"src/billing/inv.py": "x = 2\n"})
        for path, text in {"src/billing/inv.py": "x = 3\n", "tests/test_inv.py": "x = 3\n", "docs/inv.md": "y\n"}.items():
            (self.repo / path).write_text(text)
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.pending()["zones"], ["src/billing"])
        self.assertEqual([r.words for r in journal.records(self.ws()) if r.kind == "start"], ["src/billing=normal"])
        self.assertTrue(all("/src/billing/" in place for place in self.pending()["dives"]))

    def test_sensitive_doc_hunk_stays_drawable_beside_code(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        (self.repo / "AGENTS.md").write_text("Never push.\n")
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pending()["zones"], [".", "a/b"])
        self.assertIn(f"{git.toplevel(str(self.repo))}/AGENTS.md:1-1", self.pending()["dives"])

    def test_copilot_instructions_alone_are_not_l0(self):
        (self.repo / ".github").mkdir()
        (self.repo / ".github/copilot-instructions.md").write_text("Never push.\n")
        result = run(self.repo, "rope", "measure")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pending()["files"], [".github/copilot-instructions.md"])

    def test_dives_capped_by_eligible_hunks(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(result.returncode, 0, result.stderr)
        pending = self.pending()
        self.assertEqual((pending["questions"], len(pending["dives"])), (2, 1))
        self.assertTrue(pending["dives"][0].startswith(f"{git.toplevel(str(self.repo))}/a/b/x.py:"))
        self.assertIsNone(pending["sealed_at"])

    def test_dives_none_for_binary_only(self):
        (self.repo / ".claude").mkdir()
        (self.repo / ".claude/logo.bin").write_bytes(b"\0\1\2\3")
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.pending()["questions"], self.pending()["dives"]), (1, []))
        self.assertIn("Questions: 1, the high question.\n", result.stdout)
        self.assertIn("in the human's language:\n  Zone ", result.stdout)
        self.assertIn(f"\n  {quiz.INSTRUCTION}\n", result.stdout)
        self.assertNotIn("hunk", result.stdout)

    def test_keep_within_budget_adds_no_question(self):
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("x = 1\n")
        (self.repo / "a/b/y.py").write_text("y = 1\n")
        result = run(self.repo, "rope", "measure", "--keep")
        self.assertEqual(result.returncode, 0, result.stderr)
        pending = self.pending()
        self.assertEqual((pending["level"], pending["questions"], len(pending["dives"]), pending["kept"]),
                         ("L2", 2, 1, False))
        self.assertEqual(pending["zones"], ["a/b"])
        self.assertEqual(pending["files"], ["a/b/x.py", "a/b/y.py"])
        self.assertEqual(pending["batch"], diff.batch_id(git.toplevel(str(self.repo))))
        self.assertIn("cordee rope diff", result.stdout)
        self.assertIn(str(self.ws() / "draft.md"), result.stdout)
        self.assertIn(str(self.ws() / "card.md"), result.stdout)
        self.assertIn(str(self.ws() / "intent.md"), result.stdout)
        self.assertIn(pending["dives"][0], result.stdout)

    def test_rope_diff_shows_untracked_without_head(self):
        (self.repo / "new.py").write_text("print('hi')\n")
        result = run(self.repo, "rope", "diff")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("+print('hi')", result.stdout)

    def test_draw_prefers_sensitive(self):
        hunks = [Hunk("AGENTS.md", 1, 2), Hunk("x.py", 1, 2)]
        ctx, cfg, rng = context(["."]), workspace.Config(), random.Random(0)
        count = {"AGENTS.md": 0, "x.py": 0}
        for _ in range(1000):
            count[rope.draw_hunks(change(hunks), ctx, cfg, 1, rng)[0].path] += 1
        self.assertGreater(count["AGENTS.md"], 2.5 * count["x.py"])

    def test_draw_weights_unfamiliar_and_taut_zones(self):
        hunks = [Hunk("a/b/x.py", 1, 1), Hunk("c/d/y.py", 1, 1)]
        ctx = context(["a/b", "c/d"])
        ctx.familiar["a/b"] = False
        rng, count = random.Random(5), {"a/b/x.py": 0, "c/d/y.py": 0}
        for _ in range(1000):
            count[rope.draw_hunks(change(hunks), ctx, workspace.Config(), 1, rng)[0].path] += 1
        self.assertGreater(count["a/b/x.py"], 1.5 * count["c/d/y.py"])

    def test_draw_only_code_hunks(self):
        hunks = [Hunk("README.md", 1, 1), Hunk("package-lock.json", 1, 1), Hunk("tests/test_x.py", 1, 1),
                 Hunk("x.py", 1, 1), Hunk("AGENTS.md", 1, 1)]
        ctx = context([".", "tests"])
        drawn = rope.draw_hunks(change(hunks), ctx, workspace.Config(), 5, random.Random(2))
        self.assertEqual(sorted(hunk.path for hunk in drawn), ["AGENTS.md", "x.py"])

    def test_draw_from_tests_when_the_batch_holds_no_code(self):
        hunks = [Hunk("tests/test_x.py", 1, 1), Hunk("tests/README.md", 1, 1)]
        drawn = rope.draw_hunks(change(hunks), context(["tests"]), workspace.Config(), 2, random.Random(2))
        self.assertEqual(sorted(hunk.path for hunk in drawn), ["tests/README.md", "tests/test_x.py"])

    def test_draw_skips_binary_and_is_distinct(self):
        hunks = [Hunk("x.py", 1, 2), Hunk("x.py", 9, 9)]
        ctx, cfg = context(["."]), workspace.Config()
        drawn = rope.draw_hunks(change(hunks, binary=["logo.png"]), ctx, cfg, 5, random.Random(1))
        self.assertEqual(sorted(h.start for h in drawn), [1, 9])
        self.assertEqual(rope.draw_hunks(change([], binary=["logo.png"]), ctx, cfg, 2, random.Random(1)), [])


class PreviousBatchTest(RepoTest):
    """measure after a graded batch: the batch is the working tree against HEAD, so an uncommitted graded batch
    would be quizzed again with the next one."""

    def setUp(self):
        super().setUp()
        self.ws = workspace.path(git.toplevel(str(self.repo)))
        commit(self.repo, {"a/b/x.py": "x = 1\n"})
        self.edit("x = 2\n")

    def edit(self, text):
        (self.repo / "a/b/x.py").write_text(text)
        (self.ws / "intent.md").write_text("Change x.\n")

    def measure(self):
        return run(self.repo, "rope", "measure")

    def graded(self):
        """measure, then what check leaves: pending.json becomes last.json."""
        result = self.measure()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (self.ws / "pending.json").replace(self.ws / "last.json")

    def test_refuses_while_the_graded_batch_is_not_committed(self):
        self.graded()
        self.edit("x = 3\n")
        result = self.measure()
        self.assertEqual((result.returncode, result.stdout),
                         (1, "Commit the previous batch first, then run cordee rope measure again.\n"))
        self.assertFalse((self.ws / "pending.json").exists())

    def test_measures_the_same_file_once_the_graded_batch_is_committed(self):
        self.graded()
        commit(self.repo, {})
        self.edit("x = 3\n")
        self.assertEqual(self.measure().returncode, 0)

    def test_measures_again_after_retry_batch(self):
        self.graded()
        self.assertEqual(run(self.repo, "rope", "tag", "retry-batch", "wrong", "value").returncode, 0)
        self.edit("x = 4\n")
        self.assertEqual(self.measure().returncode, 0)

    def test_a_skipped_batch_leaves_the_next_measure_free(self):
        self.graded()
        commit(self.repo, {})
        self.edit("x = 3\n")
        self.assertEqual(self.measure().returncode, 0)
        self.assertEqual(run(self.repo, "rope", "skip").returncode, 0)
        self.edit("x = 4\n")
        self.assertEqual(self.measure().returncode, 0)
