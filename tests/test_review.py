from cordee import git, journal, workspace
from tests.helpers import RepoTest, commit, git as repo_git, run

START = 1000.0


class ReviewTest(RepoTest):
    def setUp(self):
        super().setUp()
        self.ws = workspace.path(git.toplevel(str(self.repo)))

    def batch(self, name, minutes, answers=("high:right",), tags=()):
        journal.append(self.ws, name, "batch", ["a/b"], "L2")
        for answer in answers:
            journal.append(self.ws, name, "answer", ["a/b"], answer)
        for tag in tags:
            journal.append(self.ws, name, "tag", ["a/b"], tag)
        with open(self.ws / "times.tsv", "a") as handle:
            handle.write(f"{name}\t{START}\t{START + minutes * 60}\n")

    def test_review_numbers(self):
        journal.append(self.ws, "old", "start", ["a/b"], "", "a/b=normal")
        self.batch("b1", 1, ("high:wrong", "dive:right"), ("retry-batch",))
        self.batch("b2", 2, ("high:wrong", "dive:right"))
        self.batch("b3", 45, ("high:idk", "dive:right"), ("unclear-question",))
        self.batch("b4", 3, ("high:right", "dive:right"), ("unclear-question",))
        journal.append(self.ws, "b5", "skip", ["a/b"], "L2")
        result = run(self.repo, "rope", "review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Batches: 5",
            "Answered: 80% (4 of 5)",
            "Bypassed: 0",
            "Skips: 1",
            "Unroped commits: none",
            "Caught by retry-batch: 1",
            "Unclear questions: 25% (2 of 8)",
            "Moves to taut: 1",
            "Median quiz time: 2 min 00 s, 1 left out (over 30 min)",
            "Token share: read it in /usage.",
        ])

    def test_review_keeps_the_last_30_batches(self):
        for number in range(32):
            self.batch(f"b{number}", 1)
        result = run(self.repo, "rope", "review")
        self.assertIn("Batches: 30", result.stdout.splitlines())

    def test_review_without_history(self):
        result = run(self.repo, "rope", "review")
        self.assertEqual(result.stdout.splitlines()[:2], ["Batches: 0", "Answered: none"])
        self.assertEqual(result.stdout.splitlines()[-1], "Token share: read it in /usage.")


class UnropedTest(RepoTest):
    def setUp(self):
        super().setUp()
        commit(self.repo, {"src/app/a.py": "a = 1\n"}, "Start")

    def roped(self, files, message):
        """A batch measured, answered, then committed."""
        for path, text in files.items():
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_text(text)
        measured = run(self.repo, "rope", "measure")
        questions = 1 + measured.stdout.count("  dive: ")
        recorded = run(self.repo, "rope", "record", *["right"] * questions)
        self.assertEqual(recorded.returncode, 0, measured.stdout + recorded.stdout)
        commit(self.repo, files, message)

    def unroped(self):
        """The line after Skips and the commits listed under it."""
        result = run(self.repo, "rope", "review")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        after = lines[next(i for i, line in enumerate(lines) if line.startswith("Skips:")) + 1:]
        return after[:next(i for i, line in enumerate(after) if line.startswith("Caught"))]

    def short(self, ref="HEAD"):
        return repo_git(self.repo, "rev-parse", "--short", ref).strip()

    def test_review_counts_unroped_code_commits(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        commit(self.repo, {"src/app/a.py": "a = 3\n"}, "Without the rope")
        self.assertEqual(self.unroped(), ["Unroped commits: 50% (1 of 2)", f"  {self.short()} Without the rope"])

    def test_review_ignores_l0_commits(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        commit(self.repo, {"README.md": "Read me\n"}, "Docs")
        commit(self.repo, {"src/app/a.py": "a  =  2\n"}, "Spaces")
        repo_git(self.repo, "mv", "src/app/a.py", "src/app/b.py")
        repo_git(self.repo, "commit", "-q", "-m", "Rename")
        self.assertEqual(self.unroped(), ["Unroped commits: 0% (0 of 1)"])

    def test_review_counts_agent_instructions_commits(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        commit(self.repo, {"AGENTS.md": "Be brief\n"}, "Instructions")
        self.assertEqual(self.unroped()[0], "Unroped commits: 50% (1 of 2)")

    def test_review_matches_amended_roped_commit(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        repo_git(self.repo, "commit", "-q", "--amend", "-m", "Roped, reworded")
        self.assertEqual(self.unroped(), ["Unroped commits: 0% (0 of 1)"])

    def test_review_ignores_commits_before_first_roped_batch(self):
        commit(self.repo, {"src/app/a.py": "a = 5\n"}, "Before the rope")
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        self.assertEqual(self.unroped(), ["Unroped commits: 0% (0 of 1)"])

    def test_review_ignores_journals_without_heads(self):
        ws = workspace.path(git.toplevel(str(self.repo)))
        journal.append(ws, "old", "batch", ["src/app"], "L1")
        commit(self.repo, {"src/app/a.py": "a = 2\n"}, "Roped long ago")
        self.assertEqual(self.unroped(), ["Unroped commits: none"])

    def test_review_matches_a_skipped_batch(self):
        (self.repo / "src/app/a.py").write_text("a = 2\n")
        run(self.repo, "rope", "measure")
        commit(self.repo, {"src/app/a.py": "a = 2\n"}, "Measured, not answered")
        self.roped({"src/app/a.py": "a = 3\n"}, "Roped")
        self.assertEqual(self.unroped(), ["Unroped commits: 0% (0 of 2)"])

    def test_review_ignores_the_commits_of_others(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        (self.repo / "src/app/a.py").write_text("a = 3\n")
        repo_git(self.repo, "commit", "-aq", "-m", "Theirs", "--author=Ann <ann@example.com>")
        self.assertEqual(self.unroped(), ["Unroped commits: 0% (0 of 1)"])

    def test_review_lists_five_unroped_commits_at_most(self):
        self.roped({"src/app/a.py": "a = 2\n"}, "Roped")
        for number in range(7):
            commit(self.repo, {"src/app/a.py": f"a = {number + 10}\n"}, f"Change {number}")
        lines = self.unroped()
        self.assertEqual(lines[0], "Unroped commits: 88% (7 of 8)")
        self.assertEqual([line.split(" ", 3)[3] for line in lines[1:6]], [f"Change {n}" for n in (6, 5, 4, 3, 2)])
        self.assertEqual(lines[6:], ["  2 more."])


class UnropedFromScratchTest(RepoTest):
    def test_review_matches_a_batch_made_before_the_first_commit(self):
        files = {"src/app/a.py": "a = 1\n"}
        (self.repo / "src/app").mkdir(parents=True)
        (self.repo / "src/app/a.py").write_text(files["src/app/a.py"])
        measured = run(self.repo, "rope", "measure")
        run(self.repo, "rope", "record", *["right"] * (1 + measured.stdout.count("  dive: ")))
        commit(self.repo, files, "First")
        self.assertIn("Unroped commits: 0% (0 of 1)", run(self.repo, "rope", "review").stdout.splitlines())
