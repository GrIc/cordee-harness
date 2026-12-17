from cordee import diff, paths
from cordee.workspace import Config
from tests.helpers import RepoTest, commit
from tests.helpers import git as run_git


def lines(n, prefix="x"):
    return "".join(f"{prefix}{i} = {i}\n" for i in range(n))


class DiffTest(RepoTest):
    def top(self):
        return str(self.repo)

    def test_counts_code_lines_without_tests(self):
        commit(self.repo, {"README.md": "hi\n"})
        (self.repo / "src").mkdir()
        (self.repo / "src/a.py").write_text(lines(10) + "\n\n")
        (self.repo / "tests").mkdir()
        (self.repo / "tests/test_a.py").write_text(lines(30))
        change = diff.measure(self.top())
        self.assertEqual(change.code_lines, 12)
        self.assertEqual(change.lines, {"src/a.py": 12, "tests/test_a.py": 30})

    def test_counts_are_gits(self):
        commit(self.repo, {"src/a.py": "x0 = 0\n"})
        (self.repo / "src/a.py").write_text("x0 = 0\n\nx1 = 1\nx2 = 2\n")
        change = diff.measure(self.top())
        self.assertEqual(change.lines, {"src/a.py": 3})
        self.assertEqual(change.code_lines, 3)

    def test_untracked_file_is_new(self):
        commit(self.repo, {"src/a.py": lines(3)})
        (self.repo / "src/b.py").write_text(lines(4))
        change = diff.measure(self.top())
        self.assertEqual(change.files, ["src/b.py"])
        self.assertEqual(change.hunks, [diff.Hunk("src/b.py", 1, 4)])
        self.assertFalse(change.whitespace_only)

    def test_hunks_of_a_tracked_change(self):
        commit(self.repo, {"src/a.py": lines(10)})
        text = lines(10).replace("x2 = 2", "x2 = 20").replace("x7 = 7\n", "")
        (self.repo / "src/a.py").write_text(text)
        self.assertEqual(diff.measure(self.top()).hunks, [diff.Hunk("src/a.py", 3, 3), diff.Hunk("src/a.py", 7, 7)])

    def test_a_deleted_file_has_no_hunk_to_cite(self):
        commit(self.repo, {"src/a.py": lines(3), "src/b.py": lines(3)})
        (self.repo / "src/b.py").unlink()
        (self.repo / "src/a.py").write_text(lines(2))
        change = diff.measure(self.top())
        self.assertEqual(change.files, ["src/a.py", "src/b.py"])
        self.assertEqual(change.hunks, [diff.Hunk("src/a.py", 2, 2)])

    def test_whitespace_only(self):
        commit(self.repo, {"src/a.py": "x = 1\n"})
        (self.repo / "src/a.py").write_text("x  =  1\n\n")
        self.assertTrue(diff.measure(self.top()).whitespace_only)

    def test_renames_only(self):
        commit(self.repo, {"src/a.py": lines(5)})
        run_git(self.repo, "mv", "src/a.py", "src/b.py")
        change = diff.measure(self.top())
        self.assertTrue(change.renames_only)
        (self.repo / "src/b.py").write_text(lines(5) + "y = 1\n")
        self.assertFalse(diff.measure(self.top()).renames_only)

    def test_no_head_yet(self):
        (self.repo / "a.py").write_text(lines(2))
        run_git(self.repo, "add", "a.py")
        (self.repo / "b.py").write_text(lines(3))
        change = diff.measure(self.top())
        self.assertEqual(change.files, ["a.py", "b.py"])
        self.assertEqual(change.code_lines, 5)

    def test_text_includes_untracked_without_head(self):
        (self.repo / "new.py").write_text("hello = 1\n")
        self.assertIn("+hello = 1", diff.text(self.top()))

    def test_binary_and_odd_names(self):
        commit(self.repo, {"README.md": "hi\n"})
        (self.repo / "logo.png").write_bytes(b"\x89PNG\x00\x01\x02")
        (self.repo / "src").mkdir()
        (self.repo / "src/é t.py").write_text(lines(2))
        change = diff.measure(self.top())
        self.assertEqual(change.files, ["logo.png", "src/é t.py"])
        self.assertEqual(change.binary, ["logo.png"])
        self.assertEqual(change.hunks, [diff.Hunk("src/é t.py", 1, 2)])

    def test_user_diff_settings_do_not_change_the_measure(self):
        commit(self.repo, {"src/a.py": lines(10)})
        (self.repo / "src/a.py").write_text(lines(10).replace("x2 = 2", "x2 = 20").replace("x5 = 5", "x5 = 50"))
        (self.repo / "src/b.py").write_text(lines(2))
        expected = [diff.Hunk("src/a.py", 3, 3), diff.Hunk("src/a.py", 6, 6), diff.Hunk("src/b.py", 1, 2)]
        for setting in ("diff.mnemonicPrefix", "diff.noprefix", "diff.interHunkContext"):
            with self.subTest(setting=setting):
                run_git(self.repo, "config", setting, "5" if setting == "diff.interHunkContext" else "true")
                try:
                    change = diff.measure(self.top())
                finally:
                    run_git(self.repo, "config", "--unset", setting)
                self.assertEqual(change.files, ["src/a.py", "src/b.py"])
                self.assertEqual(change.hunks, expected)

    def test_batch_id_changes_with_diff(self):
        commit(self.repo, {"a.py": "x = 1\n"})
        (self.repo / "a.py").write_text("x = 2\n")
        first = diff.batch_id(self.top())
        self.assertEqual(len(first), 12)
        self.assertEqual(first, diff.batch_id(self.top()))
        (self.repo / "a.py").write_text("x = 3\n")
        self.assertNotEqual(first, diff.batch_id(self.top()))


class PathsTest(RepoTest):
    def test_kinds_of_paths(self):
        cfg = Config(sensitive=["src/auth/", "/secret/"], docs=["notes/"])
        self.assertTrue(paths.is_doc("guide.md", cfg) and paths.is_doc("docs/a.py", cfg))
        self.assertTrue(paths.is_doc("notes/a.py", cfg))
        self.assertFalse(paths.is_doc("src/a.py", cfg))
        self.assertTrue(paths.is_lock("poetry.lock") and paths.is_lock("package-lock.json"))
        self.assertTrue(all(paths.is_test(p) for p in ("tests/a.py", "src/test/a.py", "test_a.py", "a_test.go",
                                                       "a.spec.ts", "a.test.js")))
        self.assertFalse(paths.is_test("src/testing.py"))
        self.assertTrue(all(paths.is_sensitive(p, cfg) for p in ("AGENTS.md", "pkg/claude.md", ".claude/x.json",
                                                                 ".github/workflows/ci.yml", "src/auth/a.py",
                                                                 "a/secret/b.py")))
        self.assertFalse(paths.is_sensitive("src/a.py", cfg))

    def test_instruction_files_of_every_agent_are_sensitive(self):
        cfg = Config()
        for path in (".github/copilot-instructions.md", ".github/instructions/py.instructions.md",
                     ".github/prompts/review.prompt.md", ".github/agents/reviewer.agent.md",
                     ".github/skills/rope/SKILL.md", "GEMINI.md", "pkg/GEMINI.md", ".gemini/config.json",
                     ".agent/rules/style.md", ".cursor/rules/style.mdc", ".cursorrules"):
            self.assertTrue(paths.is_sensitive(path, cfg), path)
        self.assertFalse(paths.is_sensitive(".github/ISSUE_TEMPLATE/bug.md", cfg))
