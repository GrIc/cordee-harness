import tempfile
import unittest

from tests.helpers import repo, run


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = repo(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_version(self):
        result = run(self.repo, "--version")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "cordee 5.0.0.dev0")

    def test_unknown_command(self):
        result = run(self.repo, "nope")
        self.assertEqual(result.returncode, 1)
        self.assertIn("usage: cordee", result.stderr)
