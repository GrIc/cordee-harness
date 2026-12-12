"""The checks of a change, as the hook, audit and CI run them, and the guidance audit adds."""
import os
import re
import sys
from types import SimpleNamespace

from harness import quiz
from harness.contracts import (config, contracts, governs, highest, in_tree, listed, matches, module, own_setting,
                                risk, sensitive, show)
from harness.drift import drift
from harness.git import AGENT_EMAILS, commit_or, empty_tree, exists, git, is_agent, lines, try_git
from harness.journal import committed
from harness.size import PROSE_OR_GIT, not_code, size


QUIZ_STATES = {"quizzed": "quizzed", "bypassed": "bypassed with a reason", "own": "the human's own",
               "neither": "an agent's with neither quiz nor reason"}
QUIZZED = r"^Quiz:[^\S\n]*(feedback[^\S\n]+)?[0-9]+/[0-9]+"
QUIZ_LEVELS = ("off", "feedback", "gate")


def audit_staged(message_file=None):
    """The staged batch. Without a message file, it is judged as an agent's with no trailers."""
    message = "Agent-Assisted: yes"
    if message_file:
        with open(message_file, encoding="utf-8", errors="replace", newline="") as file:
            message = file.read()
    committed()
    tree = git("write-tree")
    batch = check(commit_or("HEAD", empty_tree()), tree, message)
    status = 0 if report(batch, message) else 1
    if batch.high:
        print(f"NOTE {', '.join(batch.high)}: high risk, the quiz cites every hunk of code and a second human's reading"
              " is recommended.", file=sys.stderr)
    # The reviewer checks its quiz here, so that a malformed one never reaches the human.
    if os.path.isfile(quiz.QUIZ):
        try:
            quiz_form(batch)
        except SystemExit as refused:
            if isinstance(refused.code, str):
                print(refused.code, file=sys.stderr)
            status = 1
    if status == 0:
        print("OK: the staged batch passes the checks.")
    loose = [path for path in batch.changed if path not in batch.governed and not batch.not_code(path)]
    if loose:
        print(f"NOTE {loose[0]}" + (f" and {len(loose) - 1} more" if len(loose) > 1 else "") + ": code in no module,"
              " judged by the repo's settings. Write its contract first when its intent is not obvious"
              " (cordee/guide/discover.md).")
    guidance(tree)
    return status


def audit_range(span):
    """CI: each commit of base..tip, with its own message."""
    base, _, tip = span.partition("..")
    # A base git does not know (a new branch, a force-push) audits the tip only.
    if exists(f"{base}^{{commit}}"):
        commits = lines(git("rev-list", "--reverse", "--no-merges", span))
    else:
        commits = [git("rev-parse", tip)]
    status = 0
    counts = {state: 0 for state in QUIZ_STATES}
    unquizzed = []
    for commit in commits:
        # Commits from before the harness was adopted are not its business; the one that removes it is.
        if not exists(f"{commit}:cordee/bin/cordee") and not exists(f"{commit}^:cordee/bin/cordee"):
            continue
        message = git("log", "-1", "--format=%B", commit)
        title = git("log", "-1", "--format=%h %s", commit)
        batch = check(commit_or(f"{commit}^", empty_tree()), commit, message)
        if report(batch, message):
            print("OK   " + title)
        else:
            print("FAIL " + title)
            status = 1
        state = quiz_state(batch, message)
        if state:
            counts[state] += 1
            if state in ("own", "neither"):
                unquizzed.append(f"  {title}: {QUIZ_STATES[state]}")
    # Shown, never failed: the human judges a commit without a quiz (decision 96).
    if any(counts.values()):
        total = sum(counts.values())
        print(f"QUIZ of {total} commit{'s' if total > 1 else ''} that would ask one: "
              + ", ".join(f"{count} {QUIZ_STATES[state]}" for state, count in counts.items() if count))
        for line in unquizzed:
            print(line)
    return status


def quiz_state(batch, message):
    """What a commit's trailers say of its quiz, None when the hook would ask none."""
    if batch.level == "none":
        return None
    if re.search(QUIZZED, message, re.M):
        return "quizzed"
    if not is_agent(message, batch.emails):
        return "own"
    if re.search(r"^Bypass-Quiz:[^\S\n]*\S", message, re.M):
        return "bypassed"
    return "neither"


def check(base, tree, message):
    """Checks the change from base to tree (commits or trees) under a commit message. Returns the batch: its changed
    files, hit, high, level (none, normal or high, none when the quiz is off), quiz (off, feedback or gate), errors
    (fatal for everyone), findings (fatal for agents only), notes, the addresses that mark an agent (emails), what counts
    as no code (not_code), the code git shows as binary (hidden), what a See line may cite besides the batch (citable)
    and the levels its quiz asks (asks)."""
    # The base's addresses too, so that the batch removing one is still judged as an agent's.
    emails = listed(tree, "agent-emails", AGENT_EMAILS, True) + listed(base, "agent-emails", AGENT_EMAILS, False)
    batch = SimpleNamespace(changed=lines(git("diff", "--name-only", "--no-renames", base, tree)), errors="",
                            findings="", notes="", hit=[], risks={}, coded=[], governed=set(), owned={}, touched=0,
                            emails=emails, not_code=not_code(base, tree), hidden=[])
    drift(batch, base, tree, message)
    # A file that steers the project or the harness asks a quiz at any risk; the base's list too, so that the batch
    # emptying the list is judged by it.
    steering = sensitive(tree, True) + sensitive(base, False)
    flagged = [path for path in batch.changed if any(matches(entry, path) for entry in steering)]
    risks = list(batch.risks.values())
    # Code outside every module takes the repo's risk. Markdown and git's own files there ask no quiz: the human reads
    # their diff.
    loose = any(path not in batch.governed and not PROSE_OR_GIT.search(path) for path in batch.changed)
    repo = [risk(tree, None, True), risk(base, None, False)] if loose else []
    risks += repo
    size(batch, base, tree, message, gated(batch, flagged, "high" in repo))
    batch.level = highest(risks or ["none"])
    if flagged:
        batch.level = highest([batch.level, "normal"])
    # The strictest of the modules the batch changes, the repo's for code in none, and in the base too, so that a batch
    # never lowers its own quiz.
    owners = [f"cordee/modules/{name}.md" for name in batch.hit] + ([None] if loose or not batch.hit else [])
    batch.quiz = max([quiz_level(tree, contract, True) for contract in owners]
                     + [quiz_level(base, contract, False) for contract in owners], key=QUIZ_LEVELS.index)
    if batch.quiz == "off":
        batch.level = "none"
    batch.high = [name for name in batch.hit if batch.risks[name] == "high"] if batch.level == "high" else []
    batch.citable = set(contracts(tree) + [path for path in quiz.MAPS if in_tree(tree, path)])
    risky = flagged + [path for name in batch.high for path in batch.owned.get(name, [])]
    batch.asks = {"code": [path for path in dict.fromkeys(risky) if not batch.not_code(path)],
                  "contract": contract_asked(batch, base, tree), "map": map_asked(base, tree)}
    return batch


def gated(batch, flagged, loose_high):
    """What the batch changes that makes it refused over batch-lines, None when it only gets a note: sensitive code,
    code of a module at high risk, or code in no module in a repo at high risk. A contract is Markdown: it does not
    gate."""
    code = [path for path in flagged if not batch.not_code(path)]
    if code:
        return f"sensitive {code[0]}"
    high = [name for name in batch.hit if batch.risks[name] == "high" and f"cordee/modules/{name}.md" in batch.coded]
    if high:
        return f"{high[0]}, a module at high risk"
    return "code in no module, at high risk" if loose_high else None


def contract_asked(batch, base, tree):
    """Why the batch's quiz asks a contract question, None when it need not: a contract whose criteria change, or a
    module another depends on."""
    for path in dict.fromkeys(contracts(tree) + contracts(base)):
        if path in batch.changed and criteria(f"{tree}:{path}") != criteria(f"{base}:{path}"):
            return f"{path} changes its criteria"
    for path in contracts(tree):
        used = [name for name in depends(f"{tree}:{path}") if name in batch.hit]
        if used:
            return f"{module(path)} depends on {used[0]}"
    return None


def map_asked(base, tree):
    """Why the batch's quiz asks a map question, None when it need not: a module, a depends link or a row of the map
    that the batch adds."""
    for path in contracts(tree):
        if path not in contracts(base):
            return f"the batch adds {path}"
        added = set(depends(f"{tree}:{path}")) - set(depends(f"{base}:{path}"))
        if added:
            return f"{module(path)} depends on {sorted(added)[0]} now"
    if map_rows(tree) - map_rows(base):
        return f"the batch adds a row to {quiz.MAPS[0]}"
    return None


def criteria(revision):
    """A contract's criteria: the lines past its front matter that start a list item or continue one."""
    body = re.split(r"^---[^\S\n]*$", (show(revision) or "").replace("\r", ""), maxsplit=2, flags=re.M)[-1]
    return [line for line in body.split("\n") if re.match(r"- |\s+\S", line)]


def depends(revision):
    """The modules a contract builds on, as its depends line lists them."""
    return re.sub(r"[][,]", " ", own_setting(revision, "depends") or "").split()


def map_rows(tree):
    """The table rows of the map, without their separator lines."""
    return {line for line in lines(show(f"{tree}:{quiz.MAPS[0]}") or "")
            if line.startswith("|") and not re.fullmatch(r"[|:\s-]+", line)}


def quiz_level(tree, contract, checked):
    """The quiz setting of a contract in a tree: its own, else that of cordee/config.yml, else gate; the repo's alone
    without a contract. Another value stops the command when checked (the tree), and counts as gate otherwise (the
    base), so that the commit fixing it passes."""
    own = own_setting(f"{tree}:{contract}", "quiz") if contract else None
    found = own or config(tree, "quiz") or "gate"
    if found in QUIZ_LEVELS:
        return found
    if checked:
        sys.exit(f"ERROR {contract if own else 'cordee/config.yml'}: quiz is {found}. Write off, feedback or gate.")
    return "gate"


def quiz_form(batch):
    """The quiz as audit wants it: its form, and at high risk See lines that cite every hunk of code."""
    quiz.form(batch)
    covered, total, missed = batch.coverage
    if batch.level == "high" and covered != total:
        sys.exit(f"QUIZ.md cites {covered} of {total} hunks of code; at high risk, its See lines cite them all."
                 f" Missed: {', '.join(missed)}.")


def report(batch, message):
    """Prints what the checks found, and whether the commit may go on."""
    sys.stderr.write(batch.notes)
    if batch.errors:
        sys.stderr.write(batch.errors + batch.findings)
        return False
    if not batch.findings:
        return True
    if is_agent(message, batch.emails):
        sys.stderr.write("Refused, agent-assisted batch:\n" + batch.findings)
        return False
    sys.stderr.write("Warnings only, nothing marks this commit as an agent's; if one wrote it, add Agent-Assisted: yes"
                     " and ask for its quiz:\n" + batch.findings)
    return True


def guidance(tree):
    """Guidance for the agent, never a refusal: governs paths that match nothing, and the project's markdown against the
    code it governs (WORKFLOW.md, guide/ and kit_lines() are the kit's)."""
    paths = []
    for contract in contracts(tree):
        for path in governs(f"{tree}:{contract}"):
            paths.append(path)
            if not in_tree(tree, path) and not git("ls-files", "--", path):
                print(f"NOTE {contract}: {path} matches no tracked file, a typo or code still to come.")
    markdown = nonblank("cordee/*.md", "AGENTS.md", ":!cordee/WORKFLOW.md", ":!cordee/GETTING-STARTED.md",
                        ":!cordee/REFERENCE.md", ":!cordee/guide/") - kit_lines()
    if not paths:
        print(f"NOTE {markdown} lines of markdown, no contract yet.")
        return
    code = nonblank(*paths, ":!*.md")
    print(f"NOTE {markdown} lines of markdown for {code} lines of governed code, ratio"
          f" {markdown / code if code else 0:.2f} (guideline: at most 1).")


def kit_lines():
    """The kit's lines in the project's markdown: its block in AGENTS.md, and the rows of coding-style.md still to
    settle or to fill."""
    agents = [line.strip() for line in lines(try_git("grep", "-h", "-v", "-e", "^[[:space:]]*$", "--", "AGENTS.md"))]
    start, end = "<!-- cordee -->", "<!-- /cordee -->"
    block = agents.index(end) - agents.index(start) + 1 if start in agents and end in agents else 0
    rows = try_git("grep", "-h", "-c", "-e", "to settle", "-e", "to fill at", "--", "cordee/coding-style.md")
    return block + int(rows or 0)


def nonblank(*paths):
    """The lines that are not blank in the tracked text files of these pathspecs."""
    counts = try_git("grep", "-I", "-h", "-c", "-v", "-e", "^[[:space:]]*$", "--", *paths) or ""
    return sum(int(count) for count in lines(counts))
