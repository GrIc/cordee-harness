import io
import json
import os
import random
from contextlib import redirect_stdout
from unittest import mock

from cordee import diff, editor, git, journal, quiz, rope, workspace
from tests.helpers import DRAFT, RepoTest, git as run_git, run


class SealTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.top = git.toplevel(str(self.repo))
        self.ws = workspace.path(self.top)
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("def f(n):\n    return 1\n")
        self.path = f"{self.top}/a/b/x.py"
        self.pending = {"batch": diff.batch_id(self.top), "level": "L2", "zones": ["a/b"], "questions": 2,
                        "dives": [f"{self.path}:1-2"], "kept": False, "sealed_at": None, "files": ["a/b/x.py"]}
        (self.ws / "pending.json").write_text(json.dumps(self.pending))
        journal.append(self.ws, "old", "start", ["a/b"], "", "a/b=normal")
        (self.ws / "intent.md").write_text("Fix the rounding.\nOnly in invoices.\n")
        self.quiz = workspace.quiz_file(self.top)

    def draft(self, text):
        (self.ws / "draft.md").write_text(text)

    def good(self):
        return DRAFT.format(path=self.path)

    def test_seal_without_pending(self):
        (self.ws / "pending.json").unlink()
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (1, "No batch measured: run cordee rope measure first."))

    def test_seal_without_draft(self):
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip(), f"No draft: write {self.ws / 'draft.md'} first.")

    def test_seal_refuses_bad_drafts(self):
        good = self.good()
        hunk = f"{self.path}:1-2"
        cases = {
            "1 question, 2 expected": (good.split("## 2.")[0], "1 questions, write 2."),
            "form of 1 is dive": (good.replace("1. high:", "1. dive:"), "Question 1: form dive, write high."),
            "two ticked": (good.replace("- [ ] It crashes", "- [x] It crashes"),
                           "Question 1: tick the right answer only, and put it first."),
            "no See": (good.replace(f"See {self.path}:2-2\n", ""),
                       "Question 2: no See line: cite the places of the diff."),
            "wrong hunk": (good.replace(f"See {self.path}:2-2", "See /elsewhere/y.py:4-5"),
                           f"Question 2: See must cite {hunk}."),
            "three boxes": (good.replace("- [ ] It retries\n", ""),
                            "Question 1: 3 boxes, write three answers, then \"I don't know\"."),
            "no opening": (good[good.index("## 1."):],
                           "No opening: before question 1, say what was done, then the two lines of the brief."),
            "relative See": (good.replace(f"See {self.path}:2-2", f"See a/b/x.py:2-2, {self.path}:2-2"),
                             f"Question 2: See a/b/x.py:2-2 is not under {self.top}: write the whole path."),
        }
        for name, (text, line) in cases.items():
            self.draft(text)
            result = run(self.repo, "rope", "seal", "--no-open")
            self.assertEqual(result.returncode, 1, name)
            self.assertIn(line, result.stdout.split("\n"), name)
            self.assertFalse(self.quiz.exists(), name)
            self.assertTrue((self.ws / "draft.md").exists(), name)
        self.draft(good.split("## 2.")[0] + "## 2. high: Again?\nSee x\nHint: h\n- [x] a\n- [ ] b\n")
        lines = run(self.repo, "rope", "seal", "--no-open").stdout.strip().split("\n")
        self.assertGreaterEqual(len(lines), 3)

    def test_link_is_relative_to_the_root(self):
        self.assertEqual(quiz.link("C:/r/a/b/x.py:2-3", "C:/r"), "[a/b/x.py:2-3](a/b/x.py#L2)")
        self.assertEqual(quiz.link("/r/a/b/x.py:2", "/r"), "[a/b/x.py:2](a/b/x.py#L2)")
        self.assertEqual(quiz.link("/r/a/b/x.py", "/r"), "[a/b/x.py](a/b/x.py)")

    def test_hint_without_space(self):
        _, questions, _ = quiz.parse_draft(self.good().replace("Hint: read", "Hint:read"), self.top)
        self.assertEqual(questions[0].hint, "read the loader")

    def test_seal_writes_quiz_key_and_state(self):
        self.draft(self.good())
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.ws / "draft.md").exists())
        quiz_md = self.quiz.read_text()
        self.assertTrue(quiz_md.startswith("> Fix the rounding.\n> Only in invoices.\n\n# Arrondi des factures\n"),
                        quiz_md)
        self.assertIn("## 1. What happens when the file is missing?\n[a/b/x.py:1-3](a/b/x.py#L1)\n", quiz_md)
        key = (self.ws / "key").read_text().splitlines()
        self.assertEqual(key[0], quiz.fingerprint(self.pending["batch"]))
        self.assertTrue(key[1].endswith(" read the loader"))
        self.assertTrue(key[2].endswith(" the early return"))
        self.assertIsNotNone(json.loads((self.ws / "pending.json").read_text())["sealed_at"])

    def seal_with(self, environ):
        self.draft(self.good())
        out = io.StringIO()
        clean = {name: "" for name in ("CORDEE_EDITOR", "TERM_PROGRAM", "TERMINAL_EMULATOR", "VISUAL", "EDITOR")}
        with mock.patch.dict(os.environ, {**clean, **environ}), mock.patch.object(editor, "open_file"), \
                redirect_stdout(out):
            self.assertEqual(rope.seal(self.top, self.ws), 0)
        return out.getvalue().splitlines()

    def test_seal_tells_how_to_open_with_a_terminal_editor(self):
        self.assertEqual(self.seal_with({"EDITOR": "vim"}),
                         [f"Sealed: {self.quiz} waits for the human.",
                          f"If vim did not open it, the human runs vim {self.quiz}, or cordee rope answer, in their "
                          "own terminal."])

    def test_seal_says_nothing_more_with_the_editor_in_use(self):
        lines = self.seal_with({"TERM_PROGRAM": "vscode", "EDITOR": "vim"})
        self.assertEqual(lines, [f"Sealed: {self.quiz} waits for the human."])

    def test_seal_shuffles_and_hides_answer(self):
        opening, questions, problems = quiz.parse_draft(self.good(), self.top)
        self.assertEqual(problems, [])
        firsts, letters = set(), set()
        for seed in range(50):
            md, key = quiz.seal("Why", opening, questions, self.top, random.Random(seed))
            self.assertNotIn("[x]", md)
            boxes = [line for line in md.split("\n") if line.startswith("- [ ]")]
            self.assertEqual(boxes[3], "- [ ] Je ne sais pas")
            self.assertEqual(boxes[7], "- [ ] Je ne sais pas")
            firsts.add(boxes[0])
            fingerprint = quiz.fingerprint(diff.batch_id(self.top))
            sealed = key[1].split()[0]
            letters.add(next(letter for letter in "ABC" if quiz.hash_letter(fingerprint, 1, letter) == sealed))
        self.assertGreater(len(firsts), 1)
        self.assertEqual(letters, {"A", "B", "C"})

    def test_git_never_sees_the_quiz(self):
        self.draft(self.good())
        self.assertEqual(run(self.repo, "rope", "seal", "--no-open").returncode, 0)
        self.assertEqual(run_git(self.repo, "status", "--porcelain", "-uall"), "?? a/b/x.py\n")
        self.assertEqual(diff.measure(self.top).files, ["a/b/x.py"])
        self.assertEqual(diff.batch_id(self.top), self.pending["batch"])

    def test_exclude_adds_one_line_and_keeps_the_others(self):
        exclude = self.repo / ".git/info/exclude"
        exclude.parent.mkdir(exist_ok=True)
        exclude.write_bytes(b"/tmp/")
        for _ in range(2):
            git.exclude("QUIZ.md", self.top)
        self.assertEqual(exclude.read_bytes(), b"/tmp/\n/QUIZ.md\n")

    def test_exclude_leaves_git_alone_when_the_repo_ignores_the_quiz(self):
        (self.repo / ".gitignore").write_text("QUIZ.md\n")
        git.exclude("QUIZ.md", self.top)
        exclude = self.repo / ".git/info/exclude"
        self.assertNotIn("QUIZ.md", exclude.read_text() if exclude.exists() else "")

    def test_exclude_from_a_worktree(self):
        run_git(self.repo, "commit", "-q", "--allow-empty", "-m", "first")
        tree = self.repo.parent / "tree"
        run_git(self.repo, "worktree", "add", "-q", str(tree))
        git.exclude("QUIZ.md", git.toplevel(str(tree)))
        (tree / "QUIZ.md").write_text("q\n")
        self.assertEqual(run_git(tree, "status", "--porcelain"), "")

    def test_seal_keeps_a_quiz_that_is_not_the_ropes(self):
        self.quiz.write_text("theirs\n")
        self.pending["batch"] = diff.batch_id(self.top)
        (self.ws / "pending.json").write_text(json.dumps(self.pending))
        self.draft(self.good())
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (1, f"{self.quiz} is not the rope's: move it away, then run cordee rope seal again."))
        self.assertEqual(self.quiz.read_text(), "theirs\n")

    def test_seal_when_the_agent_cannot_write_in_git(self):
        self.draft(self.good())
        out = io.StringIO()
        denied = PermissionError(13, "denied", "/r/.git/info/exclude")
        with mock.patch.object(git, "exclude", side_effect=denied), redirect_stdout(out):
            self.assertEqual(rope.seal(self.top, self.ws, ["--no-open"]), 1)
        self.assertEqual(out.getvalue(), "Cannot write /r/.git/info/exclude: ask the human to add the line /QUIZ.md "
                                         "to it, then run cordee rope seal again.\n")
        self.assertTrue((self.ws / "draft.md").exists())
        self.assertFalse(self.quiz.exists())
