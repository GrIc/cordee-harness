import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.helpers import CORDEE, DRAFT, RepoTest, env, run
from cordee import diff, git, journal, quiz, rope, terminal, workspace


class AnswerTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.top = git.toplevel(str(self.repo))
        self.ws = workspace.path(self.top)
        (self.repo / "a/b").mkdir(parents=True)
        (self.repo / "a/b/x.py").write_text("def f(n):\n    return 1\n")
        self.path = f"{self.top}/a/b/x.py"
        pending = {"batch": diff.batch_id(self.top), "level": "L2", "zones": ["a/b"], "questions": 2,
                   "dives": [f"{self.path}:1-2"], "kept": False, "sealed_at": None, "files": ["a/b/x.py"]}
        (self.ws / "pending.json").write_text(json.dumps(pending))
        journal.append(self.ws, "old", "start", ["a/b"], "", "a/b=normal")
        (self.ws / "draft.md").write_text(DRAFT.format(path=self.path))
        (self.ws / "card.md").write_text("The card\n")
        (self.ws / "intent.md").write_text("Fix the rounding.\n")
        self.quiz = self.repo / "QUIZ.md"
        self.assertEqual(run(self.repo, "rope", "seal", "--no-open").returncode, 0)
        self.key = (self.ws / "key").read_text().splitlines()

    def right_digit(self, number):
        sealed = self.key[number].split()[0]
        return next(str(i) for i, letter in enumerate("ABC", 1)
                    if quiz.hash_letter(self.key[0], number, letter) == sealed)

    def answer(self, text):
        """Answers in this process, as from a terminal: a subprocess gets a pipe, which answer refuses."""
        out = io.StringIO()
        with mock.patch.object(terminal, "human", return_value=True), mock.patch("sys.stdin", io.StringIO(text)), \
                redirect_stdout(out):
            code = rope.answer(self.top, self.ws, workspace.config(self.ws))
        return subprocess.CompletedProcess([], code, out.getvalue())

    def test_answer_refuses_without_a_terminal(self):
        quiz_text = self.quiz.read_text()
        result = run(self.repo, "rope", "answer", input="1\n1\n")
        self.assertEqual((result.returncode, result.stdout),
                         (1, "No terminal here: the human runs cordee rope answer in their own terminal.\n"),
                         result.stderr)
        self.assertEqual(self.quiz.read_text(), quiz_text)
        self.assertTrue((self.ws / "key").exists())
        self.assertTrue((self.ws / "pending.json").exists())
        self.assertEqual([r.kind for r in journal.records(self.ws)], ["start"])

    @unittest.skipUnless(hasattr(os, "openpty"), "no pseudo-terminal on Windows")
    def test_answer_runs_in_a_terminal(self):
        primary, replica = os.openpty()
        os.write(primary, f"{self.right_digit(1)}\n4\n\n".encode())
        result = subprocess.run([sys.executable, "-X", "utf8", str(CORDEE), "rope", "answer"], cwd=self.repo,
                                env=env(self.tmp.name), stdin=replica, capture_output=True, encoding="utf-8",
                                timeout=60)
        os.close(replica)
        os.close(primary)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Question 1: right", result.stdout)
        self.assertIn("Question 2: I don't know", result.stdout)

    def test_answer_one_go(self):
        result = self.answer(f"{self.right_digit(1)}\n4\nretry-batch -- wrong table\n")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("1. What happens when the file is missing?", result.stdout)
        self.assertIn("4. Je ne sais pas", result.stdout)
        self.assertIn("Question 1: right", result.stdout)
        self.assertIn("Question 2: I don't know", result.stdout)
        self.assertIn("The card", result.stdout)
        tags = [r for r in journal.records(self.ws) if r.kind == "tag"]
        self.assertEqual([(r.value, r.words, r.zones) for r in tags], [("retry-batch", "wrong table", ["a/b"])])
        self.assertFalse(self.quiz.exists())

    def test_answer_tells_the_flow_before_the_questions(self):
        out = self.answer("").stdout
        self.assertTrue(out.startswith("> Fix the rounding.\n\n# Arrondi des factures\n"), out)
        self.assertIn(f"puis arrondit.\n\nDiagram: open {workspace.quiz_file(self.top)}\n\nZone a/b", out)
        self.assertNotIn("flowchart", out)
        self.assertNotIn("```", out)
        self.assertLess(out.index("Zone a/b"), out.index("1. What happens"))

    def test_answer_retries_bad_input(self):
        result = self.answer(f"x\n9\n{self.right_digit(1)}\n4\n\n")
        self.assertIn("Question 1: right", result.stdout)
        self.assertIn("Question 2: I don't know", result.stdout)
        self.assertEqual([r for r in journal.records(self.ws) if r.kind == "tag"], [])

    def test_three_bad_inputs_count_wrong(self):
        result = self.answer(f"x\ny\nz\n{self.right_digit(2)}\n\n")
        self.assertIn("Question 1: wrong", result.stdout)
        self.assertIn("no box ticked", result.stdout)
        self.assertIn("Question 2: right", result.stdout)

    def test_end_of_input_counts_wrong(self):
        result = self.answer("")
        self.assertIn("Question 1: wrong", result.stdout)
        self.assertIn("Question 2: wrong", result.stdout)

    def test_unknown_tag_asks_again(self):
        result = self.answer("1\n1\nnope\ntune-harness unclear-question -- slow\n")
        self.assertIn("Tags: retry-batch, tune-harness, unclear-question.", result.stdout)
        tags = [(r.value, r.words) for r in journal.records(self.ws) if r.kind == "tag"]
        self.assertEqual(tags, [("tune-harness", "slow"), ("unclear-question", "slow")])

    def test_no_quiz(self):
        (self.ws / "key").unlink()
        result = self.answer("")
        self.assertEqual((result.returncode, result.stdout.strip()),
                         (1, "No quiz to answer: wait until the agent runs cordee rope seal."))

    def test_answer_replaces_a_tick_made_in_the_editor(self):
        quiz_path = self.quiz
        text = quiz_path.read_text()
        quiz_path.write_text(text.replace("- [ ] A. ", "- [x] A. ", 1))
        result = self.answer(f"{self.right_digit(1)}\n{self.right_digit(2)}\n\n")
        self.assertIn("Question 1: right", result.stdout)
        self.assertIn("Question 2: right", result.stdout)

    def test_tags_line_prints_follow_up(self):
        result = self.answer("1\n1\nretry-batch\n")
        self.assertIn("Fix the working tree; run cordee rope measure again only if the human asks.", result.stdout)


class MinttyTest(unittest.TestCase):
    def test_mintty_pipes(self):
        self.assertTrue(terminal.mintty_pipe("\\msys-1888ae32e00d56aa-pty0-from-master"))
        self.assertTrue(terminal.mintty_pipe("\\cygwin-e022582115c10879-pty3-from-master"))
        self.assertTrue(terminal.mintty_pipe("\\msys-1888ae32e00d56aa-pty12-from-master-nat"))
        self.assertFalse(terminal.mintty_pipe("\\msys-1888ae32e00d56aa-pty0-echoloop"))
        self.assertFalse(terminal.mintty_pipe("\\msys-1888ae32e00d56aa-pty0-master-ctl"))
        self.assertFalse(terminal.mintty_pipe("\\uv\\msys-1888ae32e00d56aa-pty0-from-master"))
        self.assertFalse(terminal.mintty_pipe("\\Win32Pipes.000012ac.00000002"))
        self.assertFalse(terminal.mintty_pipe("\\uv\\0000020a-1234"))
