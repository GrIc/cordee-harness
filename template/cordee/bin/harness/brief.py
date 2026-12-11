"""What waits for the dev before a batch, and the step left in one. It names authors to coordinate, never to measure,
and never fetches."""
import itertools
import os
import re
import sys
import time
from collections import Counter

from harness import quiz
from harness.checks import check, quiz_form
from harness.contracts import config, governs
from harness.doctor import missing
from harness.git import commit_or, empty_tree, exists, git, lines, me, try_git
from harness.hooks import exclude, install
from harness.journal import committed
from harness.size import PROSE_OR_GIT

# The defaults of cordee/config.yml's review-wait-hours and abandoned-days: a pushed branch waits for a review once its
# last commit is this many hours old, and counts as abandoned past this many days.
REVIEW_WAIT_HOURS, ABANDONED_DAYS = 4, 14
# Not the project's code: what deploy writes besides cordee/ (CI files and tool settings, at the root or in a dot
# folder), and the legal files a forge creates with a new repo.
NOT_CODE_YET = re.compile(r"^(cordee/|\.|opencode\.json$|kilo\.jsonc$|(LICEN[CS]E|COPYING|NOTICE)(\.txt)?$)")
# A bot's branch, such as dependabot[bot]'s or Renovate Bot's, waits for no one in particular.
BOT = re.compile(r"\bbot\b", re.I)


def brief(module):
    """Before a batch, in a module if given."""
    address = me(strict=True)
    for line in itertools.islice(waiting(address), 3):
        print(line)
    first = first_batch()
    if first:
        print(first)
    if module:
        for line in newcomer(address, module):
            print(line)
    install_missing_hooks()


def first_batch():
    """While cordee/README.md at HEAD is still the template's, the batch that sets the harness up: once the deploy
    session is gone, nothing else leads there."""
    readme = try_git("show", "HEAD:cordee/README.md")
    if readme is None or not re.search(r"^# <Project>$", readme, re.M):
        return None
    tracked = lines(git("ls-tree", "-r", "--full-tree", "--name-only", "HEAD"))
    if any(not PROSE_OR_GIT.search(path) and not NOT_CODE_YET.match(path) for path in tracked):
        return ("ADOPT in cordee/guide/start.md is the first batch: the harness has not caught up with the code here"
                " yet, and bash cordee/bin/cordee discover shows where it is.")
    return "GENESIS in cordee/guide/start.md is the first batch: the harness is not set up yet."


def waiting(address):
    """A quiz in another worktree of the clone, then the remote branches not merged by another dev, oldest first,
    neither abandoned nor a bot's."""
    top = git("rev-parse", "--show-toplevel")
    for line in lines(git("worktree", "list", "--porcelain")):
        path = line[len("worktree "):]
        if line.startswith("worktree ") and os.path.isfile(f"{path}/QUIZ.md") and not os.path.samefile(path, top):
            yield f"A quiz waits for your answers in {path}."
    if try_git("rev-parse", "-q", "--verify", "refs/remotes/origin/HEAD") is None:
        return
    wait, abandoned = setting("review-wait-hours", REVIEW_WAIT_HOURS), setting("abandoned-days", ABANDONED_DAYS)
    refs = git("for-each-ref", "--no-merged=origin/HEAD", "--sort=committerdate",
               "--format=%(committerdate:unix) %(refname)", "refs/remotes/origin")
    for line in lines(refs):
        when, ref = line.split(" ", 1)
        hours = (int(time.time()) - int(when)) // 3600
        if hours >= abandoned * 24 or hours < wait:
            continue
        # The author through the mailmap, as git log gives it.
        email, name = git("log", "-1", "--format=%aE%x09%aN", ref).split("\t", 1)
        if email.lower() != address.lower() and not BOT.search(name):
            age = f"{hours} hours" if hours < 48 else f"{hours // 24} days"
            yield f"{ref[len('refs/remotes/'):]} waits for a review for {age}, see {name}."


def setting(key, default):
    """A whole number that cordee/config.yml sets at HEAD, else the default."""
    found = config("HEAD", key)
    if found is None:
        return default
    if not re.fullmatch(r"[0-9]+", found):
        sys.exit(f"ERROR cordee/config.yml: {key} is {found}. Write a whole number, such as {default}.")
    return int(found)


def newcomer(address, module):
    """When it is the dev's first batch in a module, says so and who delivered there most, by name, to know whom to
    ask. Says nothing in a module the dev knows, or one not committed yet."""
    contract = f"cordee/modules/{module}.md"
    if not exists(f"HEAD:{contract}"):
        return []
    authors = Counter()
    log = git("log", "--no-merges", "--format=%aE%x09%aN", "--", contract, *governs(f"HEAD:{contract}"))
    for email, name in (line.split("\t") for line in lines(log)):
        if email.lower() == address.lower():
            return []
        authors[name] += 1
    if not authors:
        return []
    most = sorted(authors.items(), key=lambda author: (-author[1], author[0].casefold()))[:3]
    return [f"First batch of yours in {module}.", f"Who delivered there most: {', '.join(name for name, _ in most)}."]


def next_step():
    """The step of COMPILE left for the batch, read from its state in git, then the hooks it installed and the untracked
    files, which never block."""
    committed()
    print(step_left())
    install_missing_hooks()
    untracked = lines(git("ls-files", "--others", "--exclude-standard"))
    if untracked:
        print(f"Untracked, stage those of the batch: {', '.join(untracked)}.")


def install_missing_hooks():
    """Without the hooks a clone commits with no quiz nor drift check, whatever the agent was told; with hooks out of
    date the quiz stays after its commit, or the ledger notes nothing. An agent's sandbox may keep .git read-only."""
    try:
        exclude("/QUIZ.md")
        names = {name for name, _ in missing(git("rev-parse", "--git-path", "hooks"))}
        if names:
            install(names)
    except OSError as error:
        print(f"NOTE {error.filename} cannot be written from here: the human runs bash cordee/bin/cordee install-hook.")


def step_left():
    unstaged = lines(git("diff", "--name-only"))
    if not unstaged and not git("diff", "--cached", "--name-only"):
        return "step 1: " + (first_batch() or "no batch under way: agree with the human on the next change of"
                             " cordee/roadmap.md, then follow COMPILE in cordee/WORKFLOW.md.")
    if unstaged:
        return f"step 5: stage the batch, these files changed and are not staged: {', '.join(unstaged)}."
    path = git("rev-parse", "--git-path", "cordee/message")
    last_commit = try_git("log", "-1", "--format=%ct")
    if not os.path.isfile(path) or (last_commit and os.path.getmtime(path) < int(last_commit)):
        return f"step 5: write the proposed message, with Agent-Assisted: yes, to {path}."
    with open(path, encoding="utf-8", errors="replace", newline="") as file:
        message = file.read()
    batch = check(commit_or("HEAD", empty_tree()), git("write-tree"), message)
    found = batch.errors + batch.findings
    if found:
        number = 3 if re.search(r"^DRIFT", found, re.M) else 5
        return f"step {number}: fix what the audit finds.\n{found.rstrip()}"
    bypass = re.search(r"^Bypass-Quiz:[^\S\n]*\S", message, re.M)
    if bypass or (batch.level == "none" and not os.path.isfile(quiz.QUIZ)):
        return f"step 7: hand off, then the human commits with git commit -F {path}."
    if not os.path.isfile(quiz.QUIZ):
        return "step 6: a fresh reviewer reads the staged diff, reports its findings, then writes QUIZ.md and its key."
    key = quiz.key_path()
    if os.path.isfile(key) and quiz.read_lines(key)[:1] != [quiz.staged()]:
        return ("step 6: the batch changed since the quiz: send the change to the same reviewer, which checks its quiz"
                " still holds and writes the new fingerprint in the key.")
    try:
        quiz_form(batch)
    except SystemExit as refused:
        return f"step 6: the reviewer fixes its quiz. {refused.code}"
    return f"step 7: hand off, then the human answers QUIZ.md and commits with git commit -F {path}."
