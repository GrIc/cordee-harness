import unittest

from cordee import level
from cordee.diff import Change
from cordee.workspace import Config


def change(files, lines=None, code=0, whitespace=False, renames=False):
    return Change(files=files, hunks=[], lines=lines or {name: 1 for name in files}, code_lines=code,
                  whitespace_only=whitespace, renames_only=renames, binary=[])


def ctx(zones, tension="normal", familiar=True, **kwargs):
    base = dict(tension={z: tension for z in zones}, familiar={z: familiar for z in zones}, sensitive=[], kept=False,
                dive=False)
    base.update(kwargs)
    return level.Context(**base)


class LevelTest(unittest.TestCase):
    def test_strictest(self):
        self.assertEqual(level.strictest(["slack", "taut", "normal"]), "taut")
        self.assertEqual(level.strictest(["slack", "normal"]), "normal")
        self.assertEqual(level.strictest(["slack"]), "slack")

    def test_over_budget_reasons(self):
        zones = ["a", "b", "c"]
        self.assertEqual(level.over_budget(change(["a/x/f"]), zones, ctx(zones)),
                         ["3 zones touched, 2 at most at normal"])
        self.assertEqual(level.over_budget(change(["a/x/f"], code=401), ["a"], ctx(["a"])),
                         ["401 code lines, tests excluded: past 400, split"])
        self.assertEqual(level.over_budget(change(["a/x/f"], code=400), ["a"], ctx(["a"])), [])

    def test_over_budget_unfamiliar_besides_target(self):
        zones = ["a", "b"]
        self.assertEqual(level.over_budget(change([]), zones, ctx(zones, familiar=False)), [])
        zones = ["a", "b", "c"]
        self.assertEqual(level.over_budget(change([]), zones, ctx(zones, "slack", familiar=False)),
                         ["2 unfamiliar zones besides the target, 1 at most at slack"])
        self.assertEqual(level.over_budget(change([]), ["a", "b"], ctx(["a", "b"], "taut", familiar=False)),
                         ["2 zones touched, 1 at most at taut", "1 unfamiliar zones besides the target, 0 at most at "
                          "taut"])

    def test_l0_cases(self):
        cfg = Config()
        docs = change(["docs/a.md", "uv.lock"])
        self.assertTrue(level.is_l0(docs, ["docs", "."], ctx(["docs", "."]), cfg))
        self.assertFalse(level.is_l0(change([".claude/notes.md"]), [".claude"],
                                     ctx([".claude"], sensitive=[".claude/notes.md"]), cfg))
        self.assertTrue(level.is_l0(change(["a/b/c.py"], whitespace=True), ["a/b"], ctx(["a/b"]), cfg))
        self.assertTrue(level.is_l0(change(["a/b/c.py"], renames=True), ["a/b"], ctx(["a/b"]), cfg))
        micro = change(["a/b/c.py"], lines={"a/b/c.py": 5})
        self.assertTrue(level.is_l0(micro, ["a/b"], ctx(["a/b"], "slack"), cfg))
        self.assertFalse(level.is_l0(micro, ["a/b"], ctx(["a/b"], "normal"), cfg))
        self.assertFalse(level.is_l0(micro, ["a/b"], ctx(["a/b"], "slack", familiar=False), cfg))
        self.assertFalse(level.is_l0(change(["a/b/c.py"], lines={"a/b/c.py": 6}), ["a/b"], ctx(["a/b"], "slack"), cfg))
        two = change(["a/b/c.py", "a/b/d.py"])
        self.assertFalse(level.is_l0(two, ["a/b"], ctx(["a/b"], "slack"), cfg))

    def test_l2_triggers(self):
        cfg, one, zones = Config(), change(["a/b/c.py"], lines={"a/b/c.py": 50}), ["a/b"]
        self.assertEqual(level.level(one, zones, ctx(zones), cfg), "L1")
        self.assertEqual(level.level(one, zones, ctx(zones, sensitive=["a/b/c.py"]), cfg), "L2")
        self.assertEqual(level.level(one, zones, ctx(zones, familiar=False), cfg), "L2")
        self.assertEqual(level.level(one, zones, ctx(zones, "taut"), cfg), "L2")
        self.assertEqual(level.level(one, zones, ctx(zones, kept=True), cfg), "L2")
        self.assertEqual(level.level(one, zones, ctx(zones, dive=True), cfg), "L2")
        self.assertEqual(level.level(change(["a/b/c.py"], whitespace=True), zones, ctx(zones), cfg), "L0")

    def test_sensitive_doc_is_not_l2(self):
        cfg, doc, zones = Config(), change(["docs/a.md", "a/b/c.py"]), ["a/b", "docs"]
        self.assertEqual(level.level(doc, zones, ctx(zones, sensitive=["docs/a.md"]), cfg), "L1")

    def test_questions(self):
        self.assertEqual(level.questions("L1", False), 1)
        self.assertEqual(level.questions("L2", False), 2)
        self.assertEqual(level.questions("L1", True), 2)
        self.assertEqual(level.questions("L2", True), 3)


if __name__ == "__main__":
    unittest.main()
