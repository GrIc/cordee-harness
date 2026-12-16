import io
import os
import json
import ntpath
import random
from contextlib import redirect_stdout
from unittest import mock

from cordee import diff, editor, git, journal, quiz, rope, workspace
from tests.helpers import RepoTest, run

GOOD = """## 1. high: What happens when the file is missing?
See {intent}, {path}:1-3
Hint: read the loader
- [x] It starts empty
- [ ] It crashes
- [ ] It retries

## 2. dive: What does f return for 0?
See {path}:2-2
Hint: the early return
- [x] 1
- [ ] 0
- [ ] None
"""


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

    def draft(self, text):
        (self.ws / "draft.md").write_text(text)

    def good(self):
        return GOOD.format(intent=self.ws / "intent.md", path=self.path)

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
                       "Question 2: no See line: cite the intent and the places of the diff."),
            "wrong hunk": (good.replace(f"See {self.path}:2-2", "See /elsewhere/y.py:4-5"),
                           f"Question 2: See must cite {hunk}."),
            "two boxes": (good.replace("- [ ] It retries\n", ""), "Question 1: 2 boxes, write three."),
            "relative See": (good.replace(f"See {self.path}:2-2", f"See a/b/x.py:2-2, {self.path}:2-2"),
                             "Question 2: See a/b/x.py:2-2 is not an absolute path: copy the path the brief gives."),
        }
        for name, (text, line) in cases.items():
            self.draft(text)
            result = run(self.repo, "rope", "seal", "--no-open")
            self.assertEqual(result.returncode, 1, name)
            self.assertIn(line, result.stdout.split("\n"), name)
            self.assertFalse((self.ws / "quiz.md").exists(), name)
            self.assertTrue((self.ws / "draft.md").exists(), name)
        self.draft(good.split("## 2.")[0] + "## 2. high: Again?\nSee x\nHint: h\n- [x] a\n- [ ] b\n")
        lines = run(self.repo, "rope", "seal", "--no-open").stdout.strip().split("\n")
        self.assertGreaterEqual(len(lines), 3)

    def test_link_is_relative_to_the_quiz_folder(self):
        base = self.ws
        rel = os.path.relpath(self.path, base).replace(os.path.sep, "/")
        self.assertEqual(quiz.link(f"{self.path}:2-3", self.top, base), f"[a/b/x.py:2-3]({rel}#L2)")
        self.assertEqual(quiz.link(f"{self.path}:2", self.top, base), f"[a/b/x.py:2]({rel}#L2)")
        self.assertEqual(quiz.link(self.path, self.top, base), f"[a/b/x.py]({rel})")
        self.assertEqual(quiz.link(str(base / "intent.md"), self.top, base),
                         "[intent.md](intent.md)")

    def test_see_accepts_a_windows_absolute_path(self):
        with mock.patch.object(quiz.os, "path", ntpath):
            _, problems = quiz.parse_draft(GOOD.format(intent="C:/ws/intent.md", path="C:/r/a/b/x.py"))
        self.assertEqual(problems, [])

    def test_link_uses_slashes_on_windows(self):
        with mock.patch.object(quiz.os, "path", ntpath):
            text = quiz.link("C:/r/a/b/x.py:2-3", "C:/r", "C:\\home\\.cordee\\workspaces\\r-1")
        self.assertEqual(text, "[a/b/x.py:2-3](../../../../r/a/b/x.py#L2)")

    def test_link_to_another_drive_is_a_file_uri(self):
        with mock.patch.object(quiz.os, "path", ntpath):
            text = quiz.link("D:/dev/my app/a.py:2-3", "D:/dev/my app", "C:\\home\\.cordee\\workspaces\\app-1")
        self.assertEqual(text, "[a.py:2-3](file:///D:/dev/my%20app/a.py#L2)")

    def test_hint_without_space(self):
        questions, _ = quiz.parse_draft(self.good().replace("Hint: read", "Hint:read"))
        self.assertEqual(questions[0].hint, "read the loader")

    def test_seal_writes_quiz_key_and_state(self):
        self.draft(self.good())
        result = run(self.repo, "rope", "seal", "--no-open")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.ws / "draft.md").exists())
        quiz_md = (self.ws / "quiz.md").read_text()
        rel = os.path.relpath(self.path, self.ws).replace(os.path.sep, "/")
        self.assertIn(f"[a/b/x.py:1-3]({rel}#L1)", quiz_md)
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
        quiz_md = self.ws / "quiz.md"
        self.assertEqual(self.seal_with({"EDITOR": "vim"}),
                         [f"Sealed: {quiz_md} waits for the human.",
                          f"If vim did not open it, the human runs vim {quiz_md}, or cordee rope answer, in their "
                          "own terminal."])

    def test_seal_says_nothing_more_with_the_editor_in_use(self):
        lines = self.seal_with({"TERM_PROGRAM": "vscode", "EDITOR": "vim"})
        self.assertEqual(lines, [f"Sealed: {self.ws / 'quiz.md'} waits for the human."])

    def test_seal_shuffles_and_hides_answer(self):
        questions, problems = quiz.parse_draft(self.good())
        self.assertEqual(problems, [])
        firsts, letters = set(), set()
        for seed in range(50):
            md, key = quiz.seal(questions, self.top, self.ws, random.Random(seed))
            self.assertNotIn("[x]", md)
            boxes = [line for line in md.split("\n") if line.startswith("- [ ]")]
            self.assertEqual(boxes[3], "- [ ] I don't know")
            self.assertEqual(boxes[7], "- [ ] I don't know")
            firsts.add(boxes[0])
            fingerprint = quiz.fingerprint(diff.batch_id(self.top))
            sealed = key[1].split()[0]
            letters.add(next(letter for letter in "ABC" if quiz.hash_letter(fingerprint, 1, letter) == sealed))
        self.assertGreater(len(firsts), 1)
        self.assertEqual(letters, {"A", "B", "C"})
        self.assertIn("(intent.md)", md)
