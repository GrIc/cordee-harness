import json

from tests.helpers import DRAFT, RepoTest, run
from cordee import diff, git, journal, quiz, workspace


class CheckTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.top = git.toplevel(str(self.repo))
        self.ws = workspace.path(self.top)
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("def f(n):\n    return 1\n")
        self.path = f"{self.top}/a/b/x.py"
        pending = {"batch": diff.batch_id(self.top), "level": "L2", "zones": ["a/b"], "questions": 2,
                   "dives": [f"{self.path}:1-2"], "kept": False, "sealed_at": None,
                   "files": ["a/b/x.py"]}
        (self.ws / "pending.json").write_text(json.dumps(pending))
        journal.append(self.ws, "old", "start", ["a/b"], "", "a/b=normal")
        self.draft()
        (self.ws / "card.md").write_text("The card\n")
        (self.ws / "intent.md").write_text("Fix the rounding.\n")
        self.quiz = self.repo / "QUIZ.md"
        self.sealed = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual(self.sealed.returncode, 0, self.sealed.stdout)
        self.key = (self.ws / "key").read_text().splitlines()

    def draft(self):
        (self.ws / "draft.md").write_text(DRAFT.format(path=self.path))

    def test_sealed_quiz_has_an_opening_and_still_grades(self):
        self.assertTrue(self.quiz.read_text().startswith("> Fix the rounding.\n\n# Arrondi des factures\n"))
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.assertIn("Question 1: right", self.check().stdout)

    def test_state_line_when_a_zone_turns_taut(self):
        self.tick({1: self.wrong_letter(1), 2: self.right_letter(2)})
        out = self.check().stdout
        self.assertIn("a/b is now taut, unless", out)
        self.assertTrue(out.index("The card") < out.index("a/b is now taut, unless"))

    def test_card_opens_with_where_from_the_harness(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        out = self.check().stdout
        self.assertIn("Where: a/b (a/b/x.py)\nThe card", out)

    def right_letter(self, number):
        sealed = self.key[number].split()[0]
        return next(letter for letter in "ABC" if quiz.hash_letter(self.key[0], number, letter) == sealed)

    def wrong_letter(self, number):
        return next(letter for letter in "ABC" if letter != self.right_letter(number))

    def tick(self, answers):
        """answers maps a question number to the labels to tick: a letter or "idk"."""
        out, number = [], 0
        for line in self.quiz.read_text().split("\n"):
            if line.startswith("## "):
                number = int(line[3:].split(".")[0])
            label = line[6] if line[7:8] == "." else "idk"
            if line.startswith("- [ ] ") and label in answers.get(number, ()):
                line = "- [x]" + line[5:]
            out.append(line)
        self.quiz.write_text("\n".join(out))

    def check(self):
        return run(self.repo, "rope", "check")

    def answers(self):
        return [r for r in journal.records(self.ws) if r.kind == "answer"]

    def test_check_counts_the_catches_of_the_month(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.assertNotIn("Agent errors caught", self.check().stdout)
        self.assertEqual(run(self.repo, "rope", "tag", "retry-batch").returncode, 0)
        pending = {"batch": diff.batch_id(self.top), "level": "L2", "zones": ["a/b"], "questions": 2,
                   "dives": [f"{self.path}:1-2"], "kept": False, "sealed_at": None}
        (self.ws / "pending.json").write_text(json.dumps(pending))
        (self.ws / "intent.md").write_text("Fix the rounding again.\n")
        self.draft()
        self.assertEqual(run(self.repo, "rope", "seal", "--no-open").returncode, 0)
        self.key = (self.ws / "key").read_text().splitlines()
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.assertIn("Agent errors caught this month: 1.", self.check().stdout)

    def test_check_grades_and_journals(self):
        self.tick({1: self.right_letter(1), 2: self.wrong_letter(2)})
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = result.stdout.split("\n")
        self.assertEqual(lines[0], "Question 1: right")
        self.assertEqual(lines[1], "Question 2: wrong")
        self.assertIn("  Hint: the early return", lines)
        self.assertNotIn("Hint: read the loader", result.stdout)
        records = journal.records(self.ws)
        self.assertEqual([r.value for r in records if r.kind == "answer"], ["high:right", "dive:wrong"])
        self.assertEqual([r.zones for r in records if r.kind == "answer"], [["a/b"], ["a/b"]])
        self.assertEqual([r.value for r in records if r.kind == "batch"], ["L2"])
        self.assertEqual(journal.tension(self.ws, "a/b", "normal"), "normal")

    def test_wrong_high_makes_zone_taut(self):
        self.tick({1: self.wrong_letter(1), 2: self.right_letter(2)})
        self.check()
        self.assertEqual(journal.tension(self.ws, "a/b", "normal"), "taut")

    def test_dive_covers_its_hunk_zone(self):
        pending = json.loads((self.ws / "pending.json").read_text())
        pending["zones"] = ["a/b", "c"]
        pending["dives"] = [f"{self.path}:1-2"]
        (self.ws / "pending.json").write_text(json.dumps(pending))
        journal.append(self.ws, "old", "start", ["c"], "", "c=normal")
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.check()
        self.assertEqual([r.zones for r in self.answers()], [["a/b", "c"], ["a/b"]])

    def test_idk_box(self):
        self.tick({1: "idk", 2: self.right_letter(2)})
        lines = self.check().stdout.split("\n")
        self.assertEqual(lines[0:2], ["Question 1: I don't know", "  Hint: read the loader"])
        self.assertEqual([r.value for r in self.answers()], ["high:idk", "dive:right"])

    def test_badly_ticked_quiz(self):
        self.tick({1: "A", 2: self.right_letter(2)})
        text = self.quiz.read_text()
        self.quiz.write_text(text.replace("- [ ] Je ne sais pas", "- [x] Je ne sais pas", 1))
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([r.value for r in self.answers()], ["high:wrong", "dive:right"])
        self.assertIn("  Problem: 2 boxes ticked", result.stdout)

    def assert_not_graded(self, result, text):
        self.assertEqual((result.returncode, result.stdout),
                         (1, "Save QUIZ.md in your editor, then run cordee rope check again.\n"), result.stderr)
        self.assertEqual(self.quiz.read_text(), text)
        for name in ("key", "pending.json", "card.md", "intent.md"):
            self.assertTrue((self.ws / name).exists(), name)
        self.assertEqual([r.kind for r in journal.records(self.ws)], ["start"])

    def test_unsaved_quiz_is_not_graded(self):
        text = self.quiz.read_text()
        self.assert_not_graded(self.check(), text)

    def test_question_left_unticked_is_not_graded(self):
        self.tick({1: self.right_letter(1)})
        text = self.quiz.read_text()
        self.assert_not_graded(self.check(), text)

    def test_crlf_quiz(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        text = self.quiz.read_text()
        self.quiz.write_bytes(text.replace("\n", "\r\n").encode())
        self.check()
        self.assertEqual([r.value for r in self.answers()], ["high:right", "dive:right"])

    def test_damaged_structure(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        text = self.quiz.read_text()
        self.quiz.write_text(text.replace("- [ ] Je ne sais pas\n", "", 1))
        result = self.check()
        self.assertIn("  Problem: the question was damaged", result.stdout)
        self.assertEqual([r.value for r in self.answers()], ["high:wrong", "dive:right"])

    def test_stale_last_card_removed(self):
        (self.ws / "card.md").unlink()
        (self.ws / "last-card.md").write_text("old\n")
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.check()
        self.assertFalse((self.ws / "last-card.md").exists())

    def test_edited_box_text(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        text = self.quiz.read_text().replace("It crashes", "It never crashes")
        self.quiz.write_text(text)
        result = self.check()
        self.assertEqual([r.value for r in self.answers()], ["high:wrong", "dive:right"])
        self.assertIn("  Problem: a box text was changed", result.stdout)

    def test_mangled_quiz_does_not_crash(self):
        self.quiz.write_text("nothing left\n")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([r.value for r in self.answers()], ["high:wrong", "dive:wrong"])
        self.assertIn("  Problem: the question was damaged", result.stdout)

    def test_card_shown_only_after_grading(self):
        self.assertNotIn("The card", self.sealed.stdout)
        self.assertNotIn("The card", run(self.repo, "rope", "measure").stdout)
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.assertIn("The card", self.check().stdout)

    def test_files_rotate(self):
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        self.check()
        self.assertFalse(self.quiz.exists())
        for name in ("key", "card.md", "pending.json", "intent.md"):
            self.assertFalse((self.ws / name).exists(), name)
        self.assertEqual((self.ws / "last-card.md").read_text(), "The card\n")
        self.assertIn("- [x] ", (self.ws / "last-quiz.md").read_text())
        last = json.loads((self.ws / "last.json").read_text())
        self.assertIsNotNone(last["sealed_at"])
        self.assertIsNotNone(last["graded_at"])

    def test_without_sealed_quiz(self):
        (self.ws / "key").unlink()
        result = self.check()
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (1, "No quiz to check: wait until the agent runs cordee rope seal."))

    def test_quiz_deleted_from_the_repo(self):
        self.quiz.unlink()
        self.assertEqual(run(self.repo, "rope").returncode, 2)
        result = self.check()
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (1, "QUIZ.md is gone from the repo's root: run cordee rope skip."))

    def test_card_never_shows_raw_mermaid(self):
        (self.ws / "card.md").write_text("The card\n\n```mermaid\nflowchart LR\n```\n")
        self.tick({1: self.right_letter(1), 2: self.right_letter(2)})
        out = self.check().stdout
        self.assertNotIn("flowchart", out)
        self.assertIn(f"The card\n\nDiagram: open {self.ws / 'last-card.md'}\n", out)

    def test_seal_refuses_when_batch_changed(self):
        self.quiz.unlink()
        (self.ws / "key").unlink()
        self.draft()
        (self.repo / "a/b/y.py").write_text("y = 2\n")
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip(), f"The batch changed since cordee rope measure: delete "
                                                f"{self.ws / 'draft.md'}, then run cordee rope measure again.")
        self.assertFalse(self.quiz.exists())
