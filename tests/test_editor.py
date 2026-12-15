import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from cordee import editor


class EditorTest(unittest.TestCase):
    def test_editor_choice(self):
        self.assertEqual(editor.command({"CORDEE_EDITOR": "subl -w", "TERM_PROGRAM": "vscode"}), ["subl", "-w"])
        self.assertEqual(editor.command({"TERM_PROGRAM": "vscode", "EDITOR": "vi"}), ["code", "-r"])
        self.assertEqual(editor.command({"TERMINAL_EMULATOR": "JetBrains-JediTerm", "EDITOR": "vi"}), ["idea"])
        self.assertEqual(editor.command({"VISUAL": "nano", "EDITOR": "vi"}), ["nano"])
        self.assertEqual(editor.command({"EDITOR": "vi"}), ["vi"])
        self.assertIsNone(editor.command({}))

    def test_open_does_not_wait(self):
        with mock.patch.object(editor.subprocess, "Popen") as popen:
            editor.open_file("/x/quiz.md", {"CORDEE_EDITOR": "code -r"})
        self.assertEqual(popen.call_args.args[0], ["code", "-r", "/x/quiz.md"])

    def test_open_prints_the_path_without_an_editor(self):
        out = io.StringIO()
        with redirect_stdout(out):
            editor.open_file("/x/quiz.md", {})
        self.assertEqual(out.getvalue().strip(), "/x/quiz.md")

    def test_open_prints_the_path_when_the_editor_is_missing(self):
        out = io.StringIO()
        with redirect_stdout(out):
            editor.open_file("/x/quiz.md", {"CORDEE_EDITOR": "no-such-editor-here"})
        self.assertEqual(out.getvalue().strip(), "/x/quiz.md")
