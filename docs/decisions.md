# Decisions

Numbers never change and no entry is deleted: a superseded entry shrinks to a line, and git keeps its text. Field
notes from the pilot (September 2026) and a second pilot (October 2026) are the evidence behind most entries.

## 1. A harness, not a kit of guides (2026-10-03)

Short guides plus sensors an agent meets without remembering them: a `commit-msg` hook and a CI step. The v1 kit was
1,700 lines of markdown and four protocols an agent had to remember to run; the pilot ran the method in about 270.
_Rejected:_ the four protocol files, the generated `SOURCE.md`, `last-sync` and `sync-repo`, dated audit reports.

## 2. One repo for spec and code (2026-10-03)

Drift is computed from the history that spec and code share. _Rejected:_ the detached topology (no shared history,
so drift becomes a ritual instead of a check).

## 3. Superseded by 40.

## 4. A native commit-msg hook (2026-10-03)

`install-hook` writes `.git/hooks/commit-msg` and never replaces a hook it did not write: it prints the line to add
instead. _Rejected:_ `core.hooksPath` (overrides the user's global hooks, such as a DCO check); pre-commit (decision 3).

## 5. The user's agent deploys it (2026-10-03)

The README tells an agent how to fetch a tag with git, copy without overwriting, merge an existing `AGENTS.md`, and
install the hook. _Rejected:_ an install script piped from curl (cannot merge what already exists); a manifest of raw
URLs to fetch one by one.

## 6. Kit files and project files apart (2026-10-03)

The kit owns `sdd/bin/`, `sdd/WORKFLOW.md`, `sdd/guide/` and a marked block of `AGENTS.md`; upgrade replaces them.
Everything else is the project's. _Rejected:_ one `sdd/README.md` mixing the workflow and the project map (every upgrade
conflicts).

## 7. Two weights: agents are blocked, humans warned (2026-10-03)

Constraints scale with how much of the change the human did not write. `Agent-Assisted: yes`, or a co-author address
listed in `AGENT_EMAILS` (Claude Code's, Codex's and Aider's), marks a batch. _Rejected:_ the same rules for every
commit (a human fixing a typo should not take a quiz); recognizing agents by name in `Co-Authored-By` (Claude is also
a first name, and "agent" shows up in human names and addresses); `Assisted-by:` as a mark (it can credit a human).

## 8. Drift per commit, waived per module (2026-10-03)

Each commit is checked against its parent; `Spec-Unchanged(<module>): <reason>` spares one module and says why in the
history. _Rejected:_ comparing the dates of the last commits on code and contract (a later contract touch hid an
earlier drift); a global `No-Spec-Impact` (7 in 19 pilot commits, exempting whole commits on free text).

## 9. Small batches, by count (2026-10-03)

An agent batch over 200 changed lines of code and tests, or touching more than one module, is refused unless the human
adds `Large-Batch: <reason>`. A module spared by `Spec-Unchanged` does not count: a file shared by two modules can
change for one of them. On the pilot, 10 of 12 code commits stayed under 160 lines; the two above were the hardest to
review. _Rejected:_ a guideline only; letting the agent judge its own batch (its `Spec-Unchanged` claims stand in the
message the human reads and commits). Up to 5% over only gets a note (2026-10-23): on the second pilot, an agent cut a
user text, a test case and a name to fit 200 lines; a higher `MAX_LINES` would only move the squeeze.

## 10. A quiz in a file (2026-10-03)

The reviewer writes `QUIZ.md` (boxes to tick) and a key hidden in `.git/`; the hook grades it. The human commits from a
terminal or an IDE button. _Rejected:_ questions asked on the terminal (no terminal behind IDE commit buttons, nor
reliably on Windows); hashed answers (the hidden key is enough for an incentive); free-text answers (fragile matching);
review attestations checked by CI (they forbid amend, rebase and squash-merge). A batch changed since its quiz
only warns (2026-10-07): refusing it cost an LLM call for each small edit.

## 11. No status, no checkboxes in contracts (2026-10-03)

Acceptance lives in test names, and a module is done when its tests pass. _Rejected:_ `status: compiled` (forgotten
for a day on two pilot modules); acceptance boxes that restate the specs. Acceptance now lives in contracts,
linked to the tests that prove it (2026-10-07, decision 20).

## 12. Flat, optional topic files (2026-10-03)

`product.md`, `design.md`, `architecture.md`, `decisions.md` and `roadmap.md` have fixed names and are created when
first needed. _Rejected:_ an `architecture/` folder; shipping empty files that read as true.

## 13. `CLAUDE.md` imports `AGENTS.md` (2026-10-03)

One line, `@AGENTS.md`. Claude Code reads `AGENTS.md` by itself only when there is no `CLAUDE.md`. _Rejected:_ no
`CLAUDE.md` (the first one a project adds would silently hide `AGENTS.md`); a symlink (checked out as a text file on
Windows by default); a sentence asking to read `AGENTS.md` (one more read to forget).

## 14. Deny lists set by the deploying agent (2026-10-03)

The agent adds `git commit`, `git push` and `--no-verify` to its own tool's deny list and says which agents only get
the instruction. _Rejected:_ shipping a `.claude/settings.json` (binds one tool only).

## 15. One builder, one fresh reviewer when possible (2026-10-03)

A new context reads the batch and writes the quiz; without sub-agents, the builder writes it and says so. _Rejected:_
a mandatory fresh reviewer (blocks agents without sub-agents); a cast of personas in one context (role-play).

## 16. No phase-id check (2026-10-03)

"The order of the work lives only in the roadmap" stays a rule in `AGENTS.md`. _Rejected:_ grepping phase ids outside
the roadmap (the pattern differs per project and would need a setting).

## 17. A lazy agent writing human-shaped code (2026-10-03)

The agent saves effort and tokens, never thought, and tells the human what it skipped. Lists follow their natural
series (the pilot's word lists had gaps and strays found one by one in the data). Coverage follows Pareto too.
_Rejected:_ fitting lists to the data alone; a coverage target.

## 18. The kit runs its own harness (2026-10-04)

`sdd/bin/sdd` runs the template's script, and one contract, `checks`, governs the script, its CI step and its tests.
Every batch on the kit goes through drift, size and the quiz, and the owner reviews it before each commit. GitHub
reads workflows only from `.github/workflows`, so the kit's audit job repeats the template's. _Rejected:_ a copy of
the script (two sources to keep in step); a symlink (a text file on Windows by default, as in decision 13); no harness
on the kit (the commit adding the script broke the size rule unnoticed).

## 19. Incentives, not locks (2026-10-04)

Every check can be bypassed: the harness helps an honest team see drift, size and understanding, it does not police
it. _Rejected:_ CI running the base branch's script, so that a batch cannot loosen its own checks.

## 20. Work in several batches (2026-10-07)

Work that takes more than one batch is planned in `sdd/changes/<slug>.md`: its why, then one section per batch with
the criteria it makes true. A fresh reviewer checks the plan and the human validates it. Each batch moves its criteria
into its module's contract and deletes its section, so the file holds only what is left; empty, it goes with its line
in `sdd/roadmap.md`, which only orders the work. Then a fresh reviewer reads each touched module whole, for a refactor
batch when it pays. A criterion is a plain sentence linked to the tests that prove it, and a link to a missing test or
file is drift. _Rejected:_ the whole plan in `roadmap.md` (it grows with the history and is read at every session);
checkboxes (stored status); planned criteria inside contracts (a contract that is not true yet); a When/Then template
(not how people write specs); a squad of personas (more tokens, no proven gain over one builder and a fresh reviewer).

## 21. The source is recorded at deploy (2026-10-09)

The deploying agent fetches the kit from the URL the human gives, GitHub by default, and writes it with the tag on the
first line of `sdd/README.md`; upgrade reads it back. A team behind an internal forge mirrors the repo, tags included.
_Rejected:_ a fork for the internal forge (two sources to keep in step); the GitHub URL hard-coded in deploy and
upgrade (unreachable or unwanted from some networks).

## 22. A token ledger by module, not by person (2026-10-25)

What agents spend is summed by module and month in the git notes `sdd-ledger`: each batch under a random key, written
by `sdd-fabrik` on the first of the month, so that no note leads to a commit, its author or its day. A batch changes
one module (decision 9), so its cost goes there; a `Large-Batch` splits by changed lines. The details (sessions,
sub-agents, MCP, skills, models) stay on the dev's machine, in the cockpit (decision 25); the ledger only reads its
`usage`, whose output is the contract. _Rejected:_ a note per commit (its author names the person: watching people,
not the product), OpenTelemetry (a collector to run), prices (they change, tokens compare).

## 23. Spend tokens where they pay (2026-10-25)

The cockpit measured the harness on real logs: a sub-agent starts at 35 to 39k tokens before reading anything, a
reviewer on Opus took 38% of the second pilot's cost, one of them 305 calls long, and `Bash` output 10%. So the
reviewer gets a smaller model than the writer's unless the batch is large or touches security or data; after a fix,
the same reviewer checks its quiz again (1 to 4k tokens in this kit; a fresh one costs about 50k, most of it its fixed
start); each batch starts in a fresh session; tests and builds print little when green. The core stays git and bash:
picking a model or resuming a sub-agent is a tool's feature, used where it exists and skipped where it does not.
_Rejected:_ a review pack that hands the reviewer its reading (the fixed start dominates, it would save little); a
terse "caveman" style for the agents (it cuts output, about 8% of the cost against about 50% for cache reads, and
blurs the quiz and the handoff, the text a human must understand).

## 24. install-hook writes the ledger's hooks (2026-10-25)

Each clone gets the `post-commit` and `pre-push` hooks with the `commit-msg` one, so that the ledger misses no
batch: without Python, `record` stops at once and `sync` has nothing to send. Each line passes in a
repo or a branch without the script, so a shared `core.hooksPath` takes them too. _Rejected:_ hook lines each dev adds
by hand (forgotten in some clones, so the ledger misses batches); an `install-hook --ledger` option (one more choice
per clone, for no saving).

## 25. The cockpit ships with the harness (2026-10-25)

`sdd/bin/cockpit` lands in each project with the other scripts. The ledger counts every dev, unless they set
`git config sdd.ledger false`, and an agent can read the dev's costs with nothing to install. A new tool still costs
agents nothing: an upgrade replaces the scripts without reading their diff. _Rejected:_ a tool each dev installs on
their PATH (most would not, the kit read as two products, and agents could not count on it); a ledger each dev joins
by choice (it names no one, and a tower that misses most batches tells nothing).

## 26. Superseded by 40.

## 27. The workflow keeps the loop, guides keep the rest (2026-10-25)

Every session reads `AGENTS.md` and `sdd/WORKFLOW.md`. The workflow keeps what each batch needs (COMPILE, the quiz,
contracts, decisions, trailers); the cases met once in a while (the first batch, a plan, the tokens, upgrade and
uninstall) move to `sdd/guide/`, linked from its top. What a session reads drops from 13.5k characters to 9.9k. The
kit block of `AGENTS.md` lists in three lines what the harness gives an agent, so that it finds the tools without the
dev. _Rejected:_ Agent Skills (each tool keeps them in its own folder, and their listing is sent with every session,
as an `AGENTS.md` line is); a `sdd help` command (a call to learn what a line can say).

## 28. The agent puts the cockpit's hints to the dev (2026-10-25)

At each handoff, the agent runs `bash sdd/bin/cockpit hints` and asks the dev about each line, with the change it
would make. A hint names a cost the logs show and what it buys: on this kit's logs of a week, seven MCP servers whose
instructions cost 95k tokens and whose tools were never called, a skill listing at 5% of the cost, 95% of it from
plugins never called here, Bash results at 10%, a context of 238k. Hints look at the dev's last 10 agent batches, and
one shown waits 10 batches before it comes back, so that most handoffs read an empty line. _Rejected:_ the agent
changing the setup on its own (MCP servers and plugins are the dev's, often for other repos); a hint at every batch
(the dev stops reading them); a window in days (a week is 30 batches for one dev and 2 for another); hints judged on
quality (the logs show what is used, not what it is worth).

## 29. A wrong quiz answer gets a hint and a way to say why (2026-10-26)

The quiz learns from the dev instead of only grading them. Under a wrong question, the hook writes in `QUIZ.md` the
key's hint and optional boxes: not understood, question unclear, the code does not do what I wanted. A wrong answer
often shows a gap of intent, not of the dev: the owner, answering from what they had asked for, found an implementation
that was not what he wanted. The block invites the dev to type *quiz feedback* to the agent, and is written once:
a new try leaves it as the dev left it, and counts nothing.
Nothing there blocks or allows a commit: the human keeps the last word. The terminal shows one line per wrong question,
the hint stays in the file next to its question. Hints point where to look and never name the box.
_Rejected:_ the quiz in the chat with the agent (tokens on every batch, the agent becomes the judge, tied to one
tool); new questions after a failure (one more round trip, nobody knows what to do next); the error rate as a measure
of what a dev knows (it measures the module and the question as much as the dev); intent questions inside the quiz
(they belong before and during the build).

## 30. The quiz journal stays on the dev's machine (2026-10-27)

The quiz journal keeps, on the dev's machine, what the dev ticked and wrote about the questions (what it keeps:
decision 37). It lives in the common git dir, so a dev working several batches in worktrees has one
journal, and it is never pushed, nor is anything taken from it (decision 36). The cockpit reads it for its hints, and
the agent reads it when the dev types *quiz feedback*: a keyword in `AGENTS.md`, so any tool that reads the file
answers it, and the agent spends nothing until the dev asks.
_Rejected:_ the merge request as the channel for feedback (it names its author); sending the agent the feedback at each
failure (tokens on every wrong answer, and the dev did not ask); a slash command (tied to one tool); a global switch for
learning (the journal stays local, the ledger already has `sdd.ledger false`).

## 31. The quiz follows the risk (2026-10-27)

The quiz weighs what a mistake costs. A contract may declare `risk: high`: the handoff and `audit` recommend a second
human's reading of a batch changing that module, whose quiz decision 39 sets. A batch of prose outside the contracts and
what modules govern (since 38) asks none: the human reads its diff, and a quiz on prose teaches little. Everything else
asks three, as before. The OWF notes (October 2026) ask for a demanding quiz and two humans on API contracts, security
and data; the owner kept the second human a recommendation, so that a dev alone can use the whole harness.
_Rejected:_ a required `Reviewed-by:` trailer at high risk (a dev alone could not commit); levels the dev declares for
themself (the risk belongs to the module, not to the person); a level guessed from the code (a rule the human cannot
read in the contract); a quiz on every Markdown change (questions on prose ask little).

## 32. Superseded by 36.

## 33. A dev new to a module is spotted from git, never from the quiz (2026-10-27)

`sdd brief <module>` tells a dev's first batch in a module from the history alone: no commit of theirs in its contract
or governed paths. The agent then offers a discovery mode, applied only on a yes, and names the devs who delivered
there most so the dev knows whom to ask. Seniority is never guessed: a senior new to a module is new to it, and a
junior who built it is not.
_Rejected:_ a junior or senior profile (the agent would judge the person); the quiz results to adapt the help (decision
29: they measure the module and the question as much as the dev); discovery mode applied without asking (the human
keeps the hand).

## 34. Name to coordinate, never to measure (2026-10-27)

`sdd brief` tells the dev what waits before they produce more: a quiz in another of their worktrees, then the remote
branches not merged after `REVIEW_WAIT_HOURS`, oldest first, each with its author's name so the dev knows whom to
see. The rope team moves at the pace of what it reviews, not of what its agents produce: one dev with several agents
and two devs reading each other meet the same line. It reads only what git already shows everyone, and never fetches.
_Rejected:_ a count of branches or waiting hours per dev (it would measure people, decision 32); a fetch at each brief
(slow, and a network call the dev did not ask for); a block until the reviews are done (the human keeps the hand, and
a dev alone has no one to wait for).

## 35. A harness that proposes its own rules (2026-10-27)

`cockpit hints` reads the quiz journal on the dev's machine: when, over their last 10 batches, a module's answers were
flagged unclear or not what they wanted twice or more, it says so, and the agent proposes the rule it would write (in
the contract, the coding style or the quiz instructions). The dev decides, and the rule comes in a batch of its own.
The harness learns from the people who use it without anyone's answers leaving their machine: only the rule does.
_Rejected:_ writing the rule without asking (the human keeps the hand); the team's quiz lines (the dev's own flags are
what they can act on, and the quiz never leaves a machine, decision 36); one flag (a single unclear question is noise,
two point at something).

## 36. The quiz stays home (2026-10-28)

Nothing the quiz learns about a dev leaves their machine: the token ledger notes tokens only, `ledger report` loses
its quiz tables and `ledger quiz` goes. Decision 32 pushed each question's title, tries and causes without a name, but a
title names its batch, and `git log` names its author: the review after the rope team found who had not understood
what, in the kit's own ledger. Even when anonymity holds, what counts is what the dev believes: one who thinks they are
read from above stops ticking "not understood", and the quiz stops being an honest moment between the dev and the
code. The `q1` lines already pushed stay: they are the owner's own quizzes on the kit, and removing them means
rewriting shared notes. The team learns from a quiz badly asked through the rule its dev proposes (decision 35).
_Rejected:_ lighter quiz lines (first try or not, unclear and not wanted only: still a measure of people that a title
or a month can point back to); a count of devs per module who passed a quiz (it counts understanding, and `git log`
already shows who worked where); rewriting the pushed notes (the kit's ledger holds only its owner's quizzes).

## 37. The journal keeps the flags, at the pass (2026-10-28)

The quiz journal gets a line only for a question the dev flagged or commented, and only when the quiz passes, when the
boxes are their last word: the time, the batch's modules, the causes, the title and the words. Its one reader, the
cockpit, needs no more. The tries, the batch fingerprint and the questions nobody flagged had a reader, the ledger,
which decision 36 removed. The post-commit hook journals it once the commit exists, so a later hook that fails journals
nothing; an amend with a new quiz journals that one too, and the cockpit counts a flag once per module, title and cause.
*quiz feedback* reads `QUIZ.md`, which holds the same, under each wrong question.
_Rejected:_ a line at every try (counted twice, read by no one); the journal in the ledger's place for a report on
the dev's own understanding (a score of themselves nobody asked for).

## 38. Markdown a module governs asks a quiz (2026-11-02)

Decision 31 spared prose outside the contracts, which the script read as any Markdown outside `sdd/modules/`. A module
may govern Markdown that carries its intent, such as templates or docs it ships: a batch there now asks a quiz like
the module's code. A batch that deletes a `risk: high` contract is judged at high risk, as one that drops the line
already was. Both were found by the review of the rope team's scripts.
_Rejected:_ sparing every Markdown file, as before (prose a module governs is its behavior); reading risk from the
staged tree only (the batch that removes a high-risk module is one to read twice).

## 39. The quiz covers the batch (2026-11-02)

Five questions said nothing of what they left out: a quiz on one function of a seven-hunk batch passed as well as one
on all of it. Each `See` line now cites one to three places, and the trailer says how many hunks of code they meet,
`Quiz: 3/3, covers 5/7`: a fact about the code, in each commit, with no aggregate, as decision 36 asks. A new file is
one hunk; a deletion is met at the line before or after it. At high risk the quiz has three questions or more and
`audit` fails until they cite every hunk; the hook never checks it, so the human is never refused for the reviewer's
miss. This supersedes the five questions of 31.
_Rejected:_ five questions (a count, not a reach); coverage on the hook (it would refuse the human for the reviewer's
quiz); a share of lines (a long new file would weigh more than the risky line beside it); questions on the technology
(they test the reader, not their grasp of this code).

## 40. The harness moves to Python 3 (2026-11-02)

The scripts grew to 825 lines of bash with awk programs inside quotes, plus 331 of Python, which the owner and the team
find hard to read, and the readers of agent logs (Claude Code, opencode, then Kilo Code and Copilot) parse JSON, which
awk does badly: the bash and Python readers of Claude Code's logs already disagree on an escaped quote. The owner
confirmed that Python 3 is on every dev machine of the team. The scripts move to Python 3, standard library only, behind
the same commands, so that the tests, which call the commands, prove the move. Decision 3 rejected Python as a runtime
to install and too heavy to copy; the team has the runtime, and the standard library keeps the copy to a few files with
no package to install. This supersedes decisions 3 (bash and git only) and 26 (the ledger's reader without Python). The
move comes after the fixes the team needs to test the harness (`sdd/changes/team-ready.md`).
_Rejected:_ bash with its awk in `.awk` files (readable in part, JSON still hard); a compiled binary (a build and a
release per platform); one big batch for fixes and move together (nobody could read it, against the harness's own
rule); the pre-commit framework (it needs pip).

## 41. The pushed ledger has no history (2026-11-03)

Each `record` was a notes commit and `sync` merged the clones' chains, so `git log --graph refs/notes/sdd-ledger`
showed each clone's notes on its own side of a merge, in commit order: matched with the agent commits of an author,
the k-th note gave each dev's cost per batch (review of 2026-11-02), against decision 22. `sync` now pushes the merged
notes as one commit with no parent, dated the first of the month by `sdd-fabrik`; the local chain is never pushed.
A lease on the fetched commit keeps a ledger pushed meanwhile from being overwritten: it is merged at the next push.
_Rejected:_ one ref per dev (it names them); squashing the local chain too (the local history names no one else).

## 42. Superseded by 43.

## 43. The quiz speaks the human's language, its block too (2026-11-03)

The owner talks to the agent in French and asked for everything the quiz shows in French, the block under a wrong
answer included: a question read in a second language tests the language as much as the code. The writer tells the
reviewer the language the human writes in. The reviewer writes the quiz in it, and, for a language other than
English, eight lines after the key's answers that word the hook's block. The journal reads the block's boxes by their
place, so it reads the same in every language. The marks the hook parses (`## `, `See`, `- [ ]`) and its messages in
the terminal stay in English, like git's own.
_Rejected:_ a language setting in the repo (a team may mix languages; the human's own words are the evidence);
translations shipped in the script (one table per language to maintain); the terminal messages translated too (the
same eight lines would not cover them, for lines read once).

## 44. Python is a firm dependency (2026-11-04)

Since the move to Python (decision 40), no check runs without it. Without Python 3.10 or later, `install-hook` fails
and says what to install, and the commit-msg hook refuses with the same words: a batch never goes in unchecked without
anyone seeing it, and `--no-verify` still passes, as for any check (decision 19). The post-commit hook, the ledger and
the hints say nothing, and never stop a commit or a push. Each command is a `sh` launcher of a few lines that tries
`python3`, `python` and `py -3` and checks the version, which also skips the stub Windows answers `python3` with until
Python is installed. 3.10 is the floor the CI pins; Ubuntu 22.04 LTS ships it. The code runs on 3.9 too (the three
suites pass under 3.9.25), but 3.9 is no longer maintained since October 2025, so a Mac whose only `python3` is
Apple's (3.9 with the Command Line Tools) needs a newer one, from python.org or Homebrew.
_Rejected:_ the hook passing silently without Python (an agent batch would go in unchecked); a Python found once at
install and written into the hooks (a dev who installs Python later would have to run `install-hook` again); bash
kept for the checks with Python for the rest (two languages to read, and the awk decision 40 left).

## 45. Only a tool's reader knows the tool (2026-11-04)

The cockpit's report and hints were written for Claude Code: they named it, took its price ratios and its log walk
from its reader, and matched MCP servers to tools by its `mcp__<server>__<tool>` names, through labels whose prefixes
they parsed back. Now a reader that can weigh its calls has `NAME`, `PRICES` and `calls`, which yields each reply as a
`Call` and fills a `Sent`: the cost of each source sent along, a kind and a name, and which MCP servers and plugins were
called. Both live in `fabrik/logs/__init__.py`. The cockpit only sums calls and reads `Sent`, for every reader that
has `calls`, so that Kilo Code or Copilot is a module in `fabrik/logs/` and nothing else.
_Rejected:_ a base class for readers (two readers, one with `calls`: a module with three names says as much); the
reader computing the whole report (each tool would write its own hints, worded differently); keeping one tool in the
cockpit until a second can weigh its calls (the next one would have to untangle it first).

## 46. A defensive finding shows its input (2026-11-04)

A finding of the fresh reviewer that adds a check, an error path or a fallback names an input the code really
receives and gets wrong; without one, the writer leaves it out and lists it in the handoff. The coding style already
refuses code "just in case", but nothing asked the same of the findings, which the writer fixes as they come. No pilot
counted such findings; the evidence is Anthropic's write-up on Scion (October 2026), whose engineers had to turn down
an over-defensive adversarial review that added complexity.
_Rejected:_ a reviewer told to skip such findings (a gap at a real boundary is one to fix); the rule in the coding
style alone (it is there already, and the findings are fixed in step 6, not against the style).

## 47. Superseded by 55.

## 48. Git's own files ask no quiz, like Markdown (2026-11-05)

A batch whose changed files are all Markdown, `.gitignore`, `.gitattributes` or `.gitkeep`, outside every module and
contract, asks no quiz, and those git files count neither in the size nor in the hunks a quiz covers. In the first
field use (opencode and Qwen, 2026-11-05), the GENESIS batch wrote the project's documents and a `.gitignore`; the
reviewer wrote no quiz, as the human expected, and the hook refused the commit. The human took the `.gitignore` out to
the next batch. These files change what git tracks, not what the product does, and the human reads them in the diff.
_Rejected:_ every dotfile (`.github/workflows/`, `.eslintrc` and `.env.example` carry behavior); a level judged on
"no hunk of code" as the coverage counts it (a lock file alone would ask nothing, and a dependency bump deserves a
question); a list the project sets (one more setting, for three files nobody debates). Decision 56 asks a quiz of
the files a `sensitive` list matches.

## 49. The human skips a quiz with a reason (2026-11-05)

`Bypass-Quiz: <reason>` in the message lets a commit pass the hook without a quiz; drift and size still apply, the
reason is required, and the trailer stays in the history. The owner asked for it: a dev with a good reason (a batch
redone after a passed quiz, an urgent fix) should not have to hide it. Today they can drop `Agent-Assisted` or use
`--no-verify`, and nothing says why.
_Rejected:_ a reason that is optional (the trace is the point); a bypass that also lifts drift and size
(`Large-Batch` and `Spec-Unchanged` already say what they lift); refusing it on a `risk: high` module (the human owns
the commit, the trailer shows the choice).

## 50. The script leads a batch, not the prose (2026-11-05)

`sdd next` reads the batch's state in git (contract, staging, message, audit, quiz) and prints the one step left, with
its number in COMPILE. A light model on Kilo Code (2026-11-05) dropped steps 4 to 7 after some 60 tool calls; the next
one may drop others. Whatever step was skipped, the state shows it, and one rule in `AGENTS.md` replaces remembering
seven steps. Strong and light models get the same guidance.
_Rejected:_ a reminder of the last steps in `AGENTS.md` (covers the steps it names, not the next one skipped);
guidance by model (a catalogue goes stale in a month, and no tool says how able its model is); a reviewer agent
written for each tool at setup (a model that skips the audit skips the reviewer too).

## 51. A module sets its own batch size, higher or lower (2026-11-06)

A contract's `batch-lines` replaces the repo's for a batch that changes that module's code, and a SIZE line names the
file that sets the limit, so that a dev sees it comes from their module and not from the repo. The plan of 3.2 had a
module only lower it; the owner asked for both ways, seeing no reason to forbid more lines where a module needs them.
A batch that changes a `batch-lines`, in a contract or in `sdd/config.yml`, is judged on its new value at once, and
gets `NOTE <file>: batch-lines goes from <old> to <new> in this batch.`, so that the human sees an agent giving itself
room, as they see a `Large-Batch` trailer. The owner flagged the first version in the quiz ("not what I wanted"): a
module that needs more lines had to commit its contract first, with a quiz of its own.
_Rejected:_ a module that only lowers the repo's limit (a module of generated code or migrations would need
`Large-Batch` at every batch); judging a batch on the smaller of its parent's value and its own (one more commit and
quiz to raise a limit, for a guard no stronger than the note); a new value without a note (nothing would show an agent
raising it); the limit applied to each module's own lines in a batch of several (such a batch needs
`Large-Batch` already).

## 52. The repo's settings live in sdd/config.yml (2026-11-06)

The kit ships `sdd/config.yml` with its defaults as comments, and an upgrade never replaces it; it holds the repo's
`batch-lines` and `risk` as flat `key: value` lines, the format of a contract's front matter, and a contract sets the
same keys for its module. GENESIS and ADOPT ask the batch size and the risk and write only what differs; a contract
does the same against the repo. Teams starting with Kilo Code and Copilot asked to set both at setup, and the only way
was to edit `size.py` or every contract, which an upgrade replaces or forgets.
_Rejected:_ real YAML (a parser outside the standard library, for two keys); settings in `AGENTS.md` (the agent reads
them, the script does not); `git config` (one clone's, not the repo's, and never reviewed in a diff); keeping
`MAX_LINES` in `size.py` as the project's knob (an upgrade replaces the file).

## 53. One to three questions below high risk (2026-11-06)

Below high risk a quiz has one to three questions, as many as what the batch changes calls for; high risk keeps three
or more, each citing every hunk of code. Three questions on a one-line fix taught nothing the first did not (asked by
the owner on 2026-11-05). What the quiz must reach is the module's risk's business, not a count: the trailer already
says how many hunks the questions cite. The note on a right answer always in the same place needs two questions.
_Rejected:_ fewer than three questions only when they cite every hunk (a rule of reach on every module, which is what
`risk: high` is for); one question for a batch without a hunk of code (the reviewer judges what a contract change
calls for).

## 54. Code outside every module takes the repo's risk (2026-11-06)

A batch is judged at the highest risk of the modules it changes, and code that no module governs counts at the risk of
`sdd/config.yml`; Markdown and git's own files outside every module still ask no quiz (decision 48). A repo set to
`risk: low` says it wants no quiz on code, and its scripts, build and CI files at the root are code of the repo like
any other; one set to `high` says a mistake costs much anywhere. The batch that lowers a risk is judged at the risk it
had, as one dropping `risk: high` already was.
_Rejected:_ code outside every module always at `normal` (a repo at `low` would still be quizzed on its root files,
which are most of a young project); always at `low` (unowned code at a `high` repo would pass with no quiz, the
opposite of what the setting says); a risk of its own for code outside every module (one more key, for what a
contract governing those files already sets).

## 55. Superseded by 77.

## 56. A sensitive file asks a quiz at any risk (2026-11-06)

Some files steer the project or the harness whatever their module's risk: the workflow, the script, the guides,
`sdd/config.yml`, `AGENTS.md`, `CLAUDE.md`, the architecture, the coding style, the product and the contracts. A
batch that changes or deletes one is judged at `normal` at least, so a repo at `low` or `intent` still reads what it
hands the agents; this supersedes 48 for those files, Markdown or not. The kit's list holds until `sdd/config.yml` sets `sensitive`,
which replaces it, and a contract's list adds to the repo's, so a module at `low` keeps its schema under a quiz. Both
lists are read in the parent and in the batch, so the batch that empties a list is judged by the old one. An entry is
a path, a folder ending with `/` or a regular expression between slashes, never split, so a path may hold a comma.
_Rejected:_ git pathspecs as in `governs` (a glob cannot say "any `.sql`, at any depth" as plainly, and `:!` reads
badly in a list meant to grow); a list in brackets (`[a, b]` splits a path with a comma; it stops the commit and shows
the `- ` form instead); a contract's list for its own files only (a module that cares about a file outside it would
have to govern it); `high` for a sensitive file (three or more questions on a one-line fix of the workflow).

## 57. Superseded by 77.

## 58. The kit's sensitive list holds what steers the agents (2026-11-06)

The kit's list adds the CI workflows (`.github/workflows/`, which replay drift and size), `.claude/` and the files
where the deploy denies `git commit` (`opencode.json`, `kilo.jsonc`, `.vscode/settings.json`), and it reads `AGENTS.md`
and `CLAUDE.md` at any depth and in any case, as one expression, since Codex and Claude Code read nested ones and a
case-insensitive disk reads `claude.md`. An agent batch at `low` could otherwise lift the deny rules, change what
steers the next agents or turn off the CI check, with no question asked (security review of affbcb0, 2026-11-06).
The list stays one a project replaces in `sdd/config.yml` (56): it grows from ten entries to fourteen.
_Rejected:_ `.github/` whole (issue templates and dependabot would ask a quiz for nothing that steers an agent); every
tool's rules folder (`.cursor/`, `.github/copilot-instructions.md`, `GEMINI.md`: a catalogue that goes stale, for tools
that also read `AGENTS.md`); `.gitlab-ci.yml` now (it comes with the GitLab CI of 3.3).

## 59. The kit ships a GitLab CI job (2026-11-06)

The template carries `.gitlab-ci.yml` beside the GitHub workflow, and the deploy copies the one of the repo's forge,
read from its remote or asked of the human. Teams on GitLab replayed drift and size only by hand, and the first team to
pilot the kit works on GitLab (2026-11-04). The job runs in branch pipelines, where jobs without rules run, from
`CI_COMMIT_BEFORE_SHA`; a new branch's base is zeros, so it audits the commits the default branch lacks. It takes the
`python:3.12` image, which has git and bash, and leaves the `workflow:` and `stages:` of the file it joins alone. A
project whose jobs run in merge request pipelines gives it their rules: the base is zeros there too. "CI for other
forges" leaves the contract's non-goals for "forges other than GitHub and GitLab". The control at the merge request,
on the roadmap, will need merge request pipelines for every job of the project that chooses it: a setting of the
project then, not a default of this job. The kit's `sensitive` list holds `.gitlab-ci.yml` beside
`.github/workflows/`, for the reason of decision 58: a batch at `low` could otherwise turn the CI check off with no
question asked.
_Rejected:_ merge request pipelines from `CI_MERGE_REQUEST_DIFF_BASE_SHA`, as planned (a job that asks for one makes
GitLab create a pipeline holding that job alone, since jobs without rules never run there; it becomes the merge
request's pipeline, and "Pipelines must succeed" stops waiting for the project's tests: fresh review of this batch);
the tip alone for a new branch (a first push of five commits would replay one); a `workflow: rules` block (it changes
every job of a project's pipeline); a file to `include:` (one more file for a dozen lines; a remote include of the kit
runs whatever its main holds); a slim or Alpine image (no git, and an install step that runners behind a proxy fail);
both CI files in every repo (a workflow that never runs looks like a check); every forge (no team asked, and they run
the same command).

## 60. Superseded by 77.

## 61. A quiz written for the batch marks it as an agent's (2026-11-07)

The hook told an agent batch only by `Agent-Assisted: yes` or an agent's co-author address, both in a message the human
may retype: a dev committing from the IDE's message box sent an agent batch in as their own, with no quiz and two
warnings, and nothing said so (review of 2026-11-07). A quiz key whose first line is the fingerprint of the staged batch
is a reviewer's proof that the batch was quizzed: the hook treats it as an agent batch and adds `Agent-Assisted: yes`
to the message, so that CI, the ledger and the history count it too. A key written for an earlier state of the batch
marks nothing, as the fingerprint already says.
_Rejected:_ asking for `QUIZ.md` as well (deleting it would skip the quiz again, silently); refusing a commit without
the trailer when a key exists (the human would have to retype what the hook can write); a trailer added by `sdd next`
or the agent (the message the human commits is not the one the agent wrote).

## 62. Brief leaves out abandoned branches and bots' (2026-11-07)

`brief` showed the three oldest remote branches not merged, so in a repo that keeps abandoned branches it printed the
same ones forever: with four branches of 2025 and one pushed five hours ago, it gave three of 600 days or more and never
the fresh one (review of 2026-11-07). A branch whose last commit is 14 days old or more (`abandoned-days` in
`sdd/config.yml`, decision 63) no longer waits, and neither does a bot's (a name ending in `[bot]` or holding the word
bot), whose updates wait for no one in particular. The order of 34 stays: the oldest review still waiting comes first.
Each branch out of the window costs no `git log`.
_Rejected:_ newest first (the review that has waited longest is the one to finish, decision 34); a fetch to see which
branches were deleted on the remote (34 never fetches); a list of bot names (each forge and tool names its own).

## 63. Every setting of a project lives in sdd/config.yml (2026-11-07)

The owner asked for every setting a project may change in `sdd/config.yml`, each named plainly, rather than in
constants of kit files that an upgrade replaces and that the upgrade guide asked an agent to keep by hand (against
52). `brief` reads `review-wait-hours` and `abandoned-days` there first, as whole numbers, with the kit's defaults shown
as comments in the file; `NOT_CODE` and `AGENT_EMAILS` follow in batches of their own. What stays in the code is what a
project does not tune: the kit's rules (the quiz's form, the risk levels), the facts of a tool (a provider's price
ratios, the shape of its logs) and the names of the harness's own files.
_Rejected:_ `sdd/config.yaml` (deployed repos already hold `sdd/config.yml`); settings in `git config` (one clone's,
never reviewed, as 52 says); one batch moving them all (several modules, beyond the size the harness asks of agents).

## 64. agent-emails and not-code are lists of the config (2026-11-07)

The two settings the upgrade guide still had an agent keep by hand in kit files, `AGENT_EMAILS` (`git.py`) and
`NOT_CODE` (`size.py`), become `agent-emails` and `not-code` in `sdd/config.yml` (decision 63). Both are written as
`sensitive` is, one entry per `- ` line, read by the same function, and each replaces the kit's list when set, the
kit's shown in the file as comments. `agent-emails` holds plain addresses, matched without case. `not-code` holds
paths, folders and expressions, lock files by default; Markdown and git's own files stay outside the code whatever it
says, since 48 rejected a list for them. A batch that changes either is judged by the stricter of its parent's list and
its own: one that drops an address is still an agent's, one that widens `not-code` still counts the lines it would
hide. The ledger and the cockpit count agent commits with the addresses at HEAD. Both come in one `Large-Batch`, not
the batches 63 announced: they share their reader in `contracts.py`, so each alone would span several modules
anyway.
_Rejected:_ the addresses as one regular expression, as the constant was (an address with a `+` or a `.` would need
escaping); the batch's own list only (an agent could hide its lines or its mark in the commit that does it); the list
adding to the kit's (a project could not stop counting an address that is a human's, such as a shared noreply).

## 65. The quiz follows what the batch changes, not who answers (2026-11-08)

A dev's batch is not only code: it may move a contract, a module's boundaries, its tests or a decision, and the dev who
commits it must show they understood that part, not only the lines. The roadmap had a quiz per role, the roles and
their fallbacks in `sdd/config.yml`, and a choice of checkpoint between commit and merge request: roles times quiz
types times checkpoints, each pair to document, test and replay in CI, and a harness that must know who is who, against
"a dev alone uses the whole harness" and "name to coordinate, never to measure" (spec of 2026-10-26). The quiz keeps
one checkpoint, the commit, and one person, the dev who commits. Two axes split what the level mixed: the risk says
how many questions, what the batch changes says what they are about (behavior, promise, structure, proof, rejected
option), each still citing the batch. The reviewer picks that by reading the diff, in the workflow's prose, not in a
rule of the script. A second human stays a recommendation with a name, as at `high` today. A merge request gets a
summary of its commits' trailers in CI, never a second quiz.
_Rejected:_ a quiz per role and the roles in the config (above); a cursor between commit and merge request (two full
modes to keep, and a quiz at the merge request is what others already offer); the PO's functional level outside git,
and run, UX and QA as levels of their own (a tool beside the repo, and question kinds cover what they would ask).

## 66. The quiz's answers stay with the reviewer until the commit (2026-11-08)

On `9852c39` the quiz proved nothing: Kilo's reviewer gave the writer each right answer in its report, the writer
printed the key while checking the state, and an agent that fixed the quiz listed its letters and why in the handoff.
Nothing forbade it. The reviewer now reports how many questions it wrote and what the audit printed, the handoff says
how many questions the quiz has, a house rule in `AGENTS.md` keeps every right box and its reason out of what reaches
the human before the commit, and only the agent that writes the quiz opens the key (the reviewer, or the writer of a
tool that cannot spawn one). *Quiz feedback* talks the questions through as the hint does: where to look, never which
box or why it is right.
_Rejected:_ hiding the key from the agents (the reviewer writes it and the hook reads it from the same clone, so any
agent there can read it too); a check that greps the handoff for letters (the handoff is not in git, and a reason
gives the answer away as well as a letter).

## 67. The size counts no blank line (2026-11-08)

`batch-lines` is there so that a human can take in what they must understand, and a blank line holds nothing to
understand: a file of 211 lines of code spaced by blank lines counted 633 lines, three times the limit. `size.py` now
reads the patch with `-U0` and counts the lines it adds or deletes that hold something other than whitespace, binary
or not; prose renamed to code counts its lines that are not blank.
_Rejected:_ `--ignore-blank-lines` (it drops only hunks whose lines are all blank, a hunk mixing code and blank lines
still counts them); counting comments out too (a comment is read, and telling one from code takes a parser per
language).

## 68. A quiz left behind is found among the commits made since its key (2026-11-08)

On 2026-11-04 the quiz of 12558ff stayed in `QUIZ.md` after a pull: the clone's shared `post-commit` predates the line
that calls `committed`, and its fallback only matched the key against HEAD's tree on `HEAD^` or `HEAD@{1}`, so a merge
on top hid the batch for good and its flagged questions never reached the journal. `committed` now reads, in one
`git log --since`, the commits made since the key was written, and matches each one's own tree and first parent. The
fingerprint is worked out in Python as the same hash `git hash-object` gave, so keys already written still match and
a pull of 200 commits costs no 200 processes. A pull with rebase rewrites the batch's parent: its quiz still stays.
_Rejected:_ the last N commits (a pull brings others' newer commits first, so any N can miss the batch); only the
commits that carry `Quiz:` (a batch committed with `--no-verify` must leave no quiz either); telling the dev the
hooks are out of date (a batch of its own, and the quiz would stay until they act).

## 69. A quiz replaced before any commit is journaled by the next fingerprint (2026-11-08)

On 2026-11-05 a demo repo took a decision from a quiz answer flagged "the code does not do what I wanted", yet its
journal was empty: the journal read only the quiz of the commit that passed, and a batch redone after a flag gets a new
quiz first. The reviewer runs `fingerprint` before writing one, so `fingerprint` now journals the flags of a quiz left
for a batch that changed since and was never committed, on the modules staged now, once per state of `QUIZ.md`. The
lines keep format v2 and no mark: `not-wanted` already says why the batch was redone. The cause is a guess, not
checked: the demo's opencode sessions are not on this machine.
_Rejected:_ a `reworked` mark in a v3 line (a new format and two readers in the cockpit, for a reason the box already
gives); journaling at each failed commit (the boxes are ticked after the hook writes the block, so the dev's last word
comes later).

## 70. `sdd doctor` says what is out of date, and the kit carries its version (2026-11-08)

The two bugs of the first field use came from a clone, not from the kit: a shared `post-commit` that predates the
`committed` line, found by reading the hooks by hand. `doctor` prints in one paste what a bug report needs: the kit's
version, Python, git and the OS, the hooks folder, the ledger on or off, the replies each log reader found in 30 days
and an audit's time. A NOTE names what to fix, and a hook counts as up to date when it runs each command of the kit's
line, so a line a hook manager rewrote still passes. `VERSION` in `fabrik/__init__.py` is raised by the human before
each tag; `doctor` compares it with the tag on the first line of `sdd/README.md` to catch an upgrade half done, and
a kit test fails when it is older than the last tag, so the test job fetches the tags.
_Rejected:_ the first line of `sdd/README.md` alone (nothing to raise, but a partial copy of the files goes unseen);
reading the version from the kit's git tags (a deployed repo has none); a doctor that fixes what it finds (the hooks
may be shared or built by a manager, and `install-hook` already writes what it may).

## 71. `next` names the hooks out of date (2026-11-08)

A hook out of date fails without a word: the quiz stays after its commit, or the ledger notes nothing, and on
2026-11-04 it took reading the hooks by hand to see it. `next`, which the agent runs again and again, now adds one line
naming the hooks that do not run a command of the kit, and sends to `doctor`, which says what to do with each.
_Rejected:_ the full list of what to add (it would repeat at each `next`, `doctor` gives it once); the line in `audit`
(CI runs it, where no hook runs); refusing the step (a check that locks, for a cause outside the batch).

## 72. The cockpit says when it no longer reads a log format (2026-11-08)

Claude Code changes its logs with each version, and a reader that stops finding replies or token counts gives figures
too low, or none, without a word. Measured on 221 logs of this machine (versions 2.1.292 to 2.1.319): 25 entry types
and 34 attachment types, of which the reader uses 6, new ones in each version; 6735 replies, none without a token
count. `report` and `hints` now say so when the logs with an entry in the window hold no reply the reader finds, or
when replies hold none of the token counts it knows, and send to `doctor` for a bug report. A log counts by its
entries, not its mtime: in four real windows the logs touched held no reply, all of them empty (14 files of 221 are
sessions closed before a prompt) or resumed without a prompt, with no entry dated in the window.
_Rejected:_ counting the entry types the reader does not know (most of them it has no use for, so it would fire on
every version); the logs' mtime (it gave those four false alarms); the same guard for opencode and Kilo Code (they
have no report yet, and `doctor` shows their replies read).

## 73. SDD-Fabrik becomes Cordee (2026-11-08)

"SDD" put the kit among the spec tools and "Fabrik" said to produce more, the opposite of its stance: agent code
enters history only as fast as a human understands it. A *cordée* is a rope team of climbers, who move at the pace of
the one who follows. `cordee` and `cordee-harness` are free on PyPI and npm (checked 2026-11-08), trademarks not
checked. The folder `sdd/` becomes `cordee/`, the command `cordee/bin/cordee`, the Python package `harness` (a package
named `cordee` would sit next to the launcher of the same name), and with them `.git/cordee/`,
`refs/notes/cordee-ledger`, `cordee.ledger`, the `# cordee` and `<!-- cordee -->` markers and the `cordee-audit` job.
Every repo running the kit belongs to its maintainer, so the kit reads no old name: `guide/from-sdd-fabrik.md` tells
an agent how to switch a repo, and the earlier decisions keep the names they were taken under.
_Rejected:_ a version that reads both names (code to keep for repos one person switches by hand); keeping
`sdd/bin/sdd` as the command (a name the kit drops, kept only to type less); `grasp`, `belay` (taken, see the notes
of 2026-11-08), `teachback`, `gotit` (free, but they name the quiz, not the pace).

## 74. The ledger syncs only what a remote has not seen (2026-11-08)

Each push fetched and pushed the ledger, even when the dev had no new note: one more round trip at every push, for
nothing to send. `sync` now keeps, per remote, the tree of the ledger it last took, in the clone's
`.git/cordee/ledger-synced`, and does nothing while ours is the same. The notes of others then reach a dev only with
their next own note, so a local `ledger report` can lag behind the remote's; `git fetch` of the ref catches it up.
_Rejected:_ `git ls-remote` before each push (still a round trip); one state for all remotes (a second remote would
never get the ledger); fetching anyway and pushing only on change (the fetch is the cost).

## 75. A test times `audit` with 40 contracts before any cache (2026-11-08)

`audit` reads each contract with its own `git show`, several times: 508 git calls, 252 of them `git show`, for one
staged batch in a repo of 40 contracts, 0.9 s on Linux. A process costs much more on Windows, where no one has timed
it. `test/run`, which CI runs on Linux, macOS and Windows, now fails when `audit` takes 3 s or more there; the cache of
`git show` by tree and path in `contracts.py` comes only if Windows goes over.
_Rejected:_ the cache now (code for a cost no one has seen); a timing job of its own in CI (a fourth suite to run
before each batch, for one test); the time printed without a limit (a number no one reads on a green run).

## 76. The reviewer asks about what the batch changes, from the lines it cites (2026-11-08)

Decision 65 split the quiz in two: the risk says how many questions, what the batch changes says what they are about.
The workflow still told the reviewer only how to ask about code. It now names a subject per kind of change: behavior
for code, the promise for a contract or `product.md`, the structure for `depends`, `governs` or `architecture.md`, what
a test pins and misses, the rejected option for a decision. Of the seven questions devs flagged in this repo's journal,
four set a scenario to run through the code ("if measure() stopped reading reader.calls() at the first Call, what
would the mcp hint say?"), all four ticked "not understood": a question is now answered from the lines its `See`
cites.
_Rejected:_ the subject as a rule of the script, by file type (a contract with code would need a pair of rules for each
mix, and the reviewer reads the diff anyway); dropping "what breaks if this line goes" (it reads one line, the trouble
was the chain across files); a question per kind of change in every batch (one to three questions, picked where the
batch weighs).

## 77. Three risks: none, normal, high (2026-11-08)

The risk now says only how many questions: none, one to three, or three or more citing every hunk; what they are about
comes from what the batch changes (65, 76). `intent` (55) asked a quiz only when a contract moved, and the step less
for a batch of tests alone (57, 60) took a level down by the links of the contracts left as they were: two rules that
set what the quiz is about through its number, with the linked and proven files `drift` gathered only for them, and a
security review was already needed to close a gap of the step (60). A contract that moves is now quizzed like code,
and a batch of tests alone at `normal` asks one to three questions on what the tests pin and miss. `low` becomes
`none`, the word for what it does. No repo used these levels, two days old, so the kit reads no old value.
_Rejected:_ keeping `low` (it names a risk, where the value says the quiz); `intent` beside the three (the reviewer
already asks about the promise when a contract moves); the step for tests on three levels (`normal` would step down to
`none`, no question on a test that may lock a bug in).

## 78. A deploy command does the copy and the upgrade, the agent the merges (2026-11-08)

The deploy had the agent copy `template/` file by file without overwriting, pick the CI file from the host of
`origin`, edit the first line of `cordee/README.md` and run `install-hook`: four steps a script does the same way each
time, and an agent may not. `bash <tmp>/template/cordee/bin/cordee deploy <source> <tag>` now does them from the
kit's clone, in Python like the rest, tested by `test/run`, and does the upgrade and the switch from SDD-Fabrik too:
it replaces the kit's own files (`cordee/bin/` and `cordee/guide/`, cleared first so deleted files go, and
`cordee/WORKFLOW.md`), replaces the marked block in `AGENTS.md` when the `cordee` or `sdd-fabrik` markers are already
there, and updates the `Deployed from` line of `cordee/README.md`. It lists the other files already in the repo; their
merges (or on upgrade, what `git diff <old> <new>` changed in them) and the deny rules, which depend on the tool the
agent runs in, stay with the agent. A host that names neither forge stops it before any write, and the human answers
through `--forge`.
_Rejected:_ a script at the kit's root, outside `template/` (nothing more in each repo, but a fourth thing to test,
that `upgrade` could never reuse); a second `upgrade` command (the same steps as `deploy` once the kit's files and
markers are replaced); the deny rules in the command (Claude Code and opencode as JSON, Kilo as JSONC, Copilot and the
others by hand: two paths for one step); appending the `AGENTS.md` block and the `@AGENTS.md` line on a first deploy
(a third of the merges, with the CI merges still to the agent); the forge from the whole URL (a GitLab repo named
`github-tools` would get the GitHub file).

## 79. The cockpit and the ledger are opted in through `tokens: true`, and deploy guides the setup (2026-11-08)

A repo that adopts Cordee for its contracts, size limit and quiz may want no token reading and no `pre-push` network
hook. `tokens` in `cordee/config.yml` is `false` by default: `install-hook` then writes only `commit-msg` and
`post-commit` (`committed`), removes a `pre-push` hook it wrote earlier, and `__main__.py` and `doctor.py` import
neither `cockpit`, `ledger` nor `logs`, so the core runs even when their files are removed. Setting `tokens: true` and
running `install-hook` adds `ledger record` to `post-commit`, writes `pre-push` (`ledger sync`), and has the workflow
run `cockpit hints` at handoff; every clone of the repo gets the same hooks from `cordee/config.yml`. During deploy,
the agent walks the human through that choice and the global `cordee/config.yml` settings (`batch-lines`, `risk`,
review waits), then points to `cordee/GETTING-STARTED.md` (daily developer cheat sheet) and `cordee/REFERENCE.md`
(complete human manual), both shipped in `template/cordee/`, replaced on upgrade, and left out of the markdown ratio.
_Rejected:_ a `--tokens` flag on `deploy` that omits the files (a second tree to test, and turning tokens on later
would need a new deploy instead of one line in `cordee/config.yml` and `install-hook`); keeping `tokens: true` as the
default (installs a `pre-push` network hook before the human has chosen it); pointing humans only to `WORKFLOW.md`
(written as terse operational instructions for agents, not as a progressive guide or full manual for humans).

## 80. CI checks the commit that removes the harness (2026-11-08)

`audit --range` skipped every commit without `cordee/bin/cordee`, there for the commits made before adoption. A push
that removes the harness in one commit and brings it back in the next, as a `deploy` gone wrong then put right does,
went through CI with that commit unchecked, and the hook, which passes in a repo without the harness, had not checked
it either. CI now skips a commit only when its parent lacks the harness too: the removal is judged like any batch,
which an agent's fails on its size, a human's only warns. A tip without the harness still fails CI, on the missing
script.
_Rejected:_ refusing any commit that removes `cordee/bin/` (removing the kit is a guided step, `guide/upgrade.md`); a
hook that fails when the script is missing (it runs in older branches and in other repos sharing the hook).

## 81. The ledger and the cockpit name the exact model (2026-11-08)

`usage` gave the ledger the model family, `opus` for `claude-opus-5-5`, and `report` showed the family too. An API of
environmental impact, or a price, needs the exact model: two versions of one family differ in both. `usage` and
`report` now name the model as the tool's log does, and `family()` goes. The notes already shared keep `opus`, and
`ledger report` shows them on lines of their own: a few weeks of history, which a reader sums by hand.
_Rejected:_ the family in the cockpit's local `report` only (a second name for one model, and the dev pays the
version, not the family); `v2` notes that `report` reads apart from `v1` (code to read old notes for a few weeks of
history); a call to an impact API (the data first, the tooling when someone needs it).

## 82. `deploy` refuses to run from a kit inside the repo (2026-11-08)

`deploy` ships in every repo's `cordee/bin/`. Run from there, `bash cordee/bin/cordee deploy`, it took the repo for the
kit: it deleted `cordee/bin/` and `cordee/guide/`, then stopped on a file copied onto itself, the harness gone and a
false tag in `cordee/README.md`. Run in the kit from `template/`, it overwrote the kit's launchers without a word. It
now stops first, when the template is the repo or a folder in it, and says to run it from a clone elsewhere.
_Rejected:_ dropping `deploy` from the copy (the upgrade runs the new kit's script, so the copy costs nothing and keeps
one tree); checking that the template holds `cordee/WORKFLOW.md` (every template does, the repo's copy too).

## 83. `Spec-Unchanged` names one module and gives a reason, or stops the commit (2026-11-08)

The check of the message split `Spec-Unchanged(a b): ...` into two modules and passed it, and passed
`Spec-Unchanged(a):` with nothing after the colon, while the rule that spares a module wants one name and a reason:
both ended in a DRIFT that told the author to add the very line they had written. The check now applies that rule and
stops the commit with an ERROR that names the fault: more than one name, no such module, or no reason.
_Rejected:_ sparing every module of a list (two ways to write one thing, and the workflow, the reference and the CI
already show one per line); a note that lets the commit go on (the module is still unspared, so the DRIFT follows).

## 84. `cordee hints` reads the quiz journal whatever `tokens` says, and a rewritten quiz is journaled (2026-11-08)

Since decision 79 a repo is at `tokens: false` by default, and only `cockpit hints`, run at handoff when tokens are on,
read the quiz journal: a default repo filled it and never heard of it (review of 2026-11-08, B2). The journal's hint
now comes from the core, `bash cordee/bin/cordee hints`, which the workflow runs at each handoff, and which runs
`cockpit hints` after it when `tokens: true`; the batches, the window and when a hint comes back move with it to
`journal.py`. `fingerprint` also journaled only a quiz whose batch had changed, so a question flagged unclear, then
asked again for the same batch, lost its flag (`cordee/issues/unclear-flag-lost-same-batch.md`). It now journals any
quiz it replaces, once per state of `QUIZ.md`; a quiz that then passes journals the same flags, which `flagged()`
already counts once.
_Rejected:_ `cockpit hints` at every handoff with the logs left unread at `tokens: false` (the core must run without
the cockpit's files); the hint in `next` (it runs at each step, and a hint mid-batch pulls the agent off it); a mark
on the journal line for a quiz rewritten (decision 69 rejected the same).

## 85. The cockpit reads Antigravity CLI (2026-11-08)

Two batches of this repo were made with Antigravity CLI and the ledger noted nothing for them (review of 2026-11-08,
section 2). A reader for it now gives `usage` its replies: the conversations of `conversation_summaries.db` whose
folder is the repo, exactly, and each one's transcript. The writer's model is the one the dev picked last in the
session, as its transcript tells the agent (`Gemini 4 Argon (High)`); a sub-agent's role and model come from the
`invoke_subagent` call that created it, in either of its two forms, the reviewer when its role names a review or a
quiz. Measured on this machine's 222 conversations: tokens appear on 5 October 2026, every reply since has them, and
all but 2 sessions name their model; on the two batches the review counted, the reader finds the same calls and
tokens to the unit. It only weighs `usage`: `report` and cost hints stay Claude Code's.
_Rejected:_ the model from `settings.json` (the dev's current pick, not the session's); the sub-agent's role from its
prompt (a prompt names a review in passing); the protobuf blobs of `conversations/<id>.db` (no published format).

## 86. `audit` reads trees and blobs in batch and reuses the staged tree (2026-11-09)

In CI, `test_audit_takes_under_3_s_with_40_contracts` (75) took 5.53 s on macOS and 11.95 s on Windows: 508 git calls
(254 `show`, 79 `ls-files`, 80 `cat-file`, 44 `ls-tree`, 42 `diff`), about 23.5 ms per process on Windows. Caching
`git show` by `(tree, path)` alone leaves 416 calls (162 `show` across `tree`, `base`, `:` and the linked test files,
plus the 254 others), still ~9.8 s on Windows and ~4.5 s on macOS. `contracts.py` now lists each tree once with `git
ls-tree --full-tree -r -t` and reads its config, contracts and linked blobs with `git cat-file --batch`, cached by blob
SHA across trees; `drift.py` and `guidance()` reuse that tree and filter `batch.changed` in memory when `governs` holds
plain paths. On 40 contracts, `audit` drops from 508 git calls (0.76 s on Linux) to 16 (0.04 s on Linux, ~0.4 s at
Windows process cost).
_Rejected:_ `@cache` on `git show` by `(tree, path)` alone (416 git calls left, still over 3 s on both macOS and
Windows); a persistent `git cat-file --batch` child process (pipe state and open handles on `.git` when tests remove a
repo on Windows); raising the 3 s limit (12 s at every commit or audit is a real wait).

## 87. The cockpit reads Copilot's CLI and VS Code's agent host (2026-11-09)

Copilot's CLI and VS Code's agent host log each session in `~/.copilot/session-state/<id>/events.jsonl` (1430 replies on
the owner's machine): `session.start` names the repo (`data.context.gitRoot`, stored with Windows backslashes on
Windows), `subagent.started` names each sub-agent's name and description by `agentId`, and `session.usage_record` gives
each reply's model and tokens (`inputTokens` including cache reads and writes, `outputTokens`, `reasoningTokens`,
`cacheReadTokens`, `cacheWriteTokens`). On the owner's machine, 135 of Gemini's 341 replies had more `reasoningTokens`
than `outputTokens`, and none of Claude's or GPT's 1089: Gemini counts reasoning apart from output, the others within.
`copilot.py` subtracts the cache from `inputTokens`, adds `reasoningTokens` for Gemini, matches `gitRoot` in any case
and with either slash, and moves `entries()` and `epoch()` to `logs/__init__.py`. The classic Copilot Chat VS Code
extension (`workspaceStorage/<hash>/chatSessions/<id>.jsonl`) will be specified separately from a team's log.
_Rejected:_ reading `~/.copilot/session-store.db` (misses VS Code's agent host sessions); adding `reasoningTokens` to
`outputTokens` for every model (double-counts reasoning on Claude and GPT).

## 88. Amending a quizzed commit checks drift and size against `HEAD^` and asks no new quiz (2026-11-09)

Once an agent batch passes its quiz, `post-commit` deletes `QUIZ.md` and `HEAD`'s message carries `Quiz: <n>/<n>`.
A human who then fixes a file and runs `git commit --amend` was blocked twice: the hook compared the staged tree with
`HEAD` instead of `HEAD^` (reporting false drift when the contract had already changed in `HEAD`), and demanded
`QUIZ.md` again. When the commit message already holds `Quiz: <n>/<n>` and no new `QUIZ.md` is on disk, `hooks.py` now
checks drift and size against `HEAD^` (as CI will on the amended commit) and keeps the `Quiz:` trailer without asking a
new quiz; if a new `QUIZ.md` is on disk, it grades it and replaces the trailer in place.
_Rejected:_ an `--amend` flag on `audit` and `fingerprint` (the human's own fix after the quiz needs no new agent round
trip, and `git reset --soft HEAD^` already covers redoing a batch with a fresh review); a `prepare-commit-msg` hook to
detect `--amend` (one more hook file to install in every clone, when `HEAD`'s `Quiz:` trailer in `.git/COMMIT_EDITMSG`
already tells a quizzed commit being amended).

## 89. A quiz to learn a module lives apart from a batch's, and cites the module at a commit (2026-11-15)

A dev who joins a team learns a module no batch changes with a quiz on its code. It goes to `LEARN.md` and
`.git/cordee/learn-key`, so the commit hook never sees it and a batch's quiz can wait beside it. Its key starts with
`learn <module> <commit>`: once HEAD moves, grading only warns, as for a batch quiz older than its batch. Its `See`
lines cite the files the module governs and the tests its contract links, at that commit, and `learn --audit` checks
that each line exists; no hunk to cover. One to three questions, whatever the module's risk. The contract is read from
the disk, so a module is learned before its contract is committed.
_Rejected:_ the tree of the module's files as the fingerprint (a pull elsewhere leaves it valid, for more code); any
tracked file in `See` (a question leaves the module); one `QUIZ.md` for both (the command refuses while a batch's quiz
waits, and the hook must tell two keys apart); three questions or more at `risk: high` (no hunk to cover, nothing for
the rule to hold).

## 90. The cockpit reads Codex (2026-11-15)

Codex 0.169 logs each thread in `~/.codex/sessions/<year>/<month>/<day>/rollout-*.jsonl` (`CODEX_HOME` moves it).
Read on this machine: 2 logs, 61 replies. The first entry, `session_meta`, names the folder (`cwd`) and, for a
sub-agent, `thread_source: subagent` and its `agent_path` (`/root/review_<task>`); a forked sub-agent's log
holds its parent's `session_meta` second, and only its own counts (9, the first at ordinal 210, past
`subagent_history_start_ordinal` 196). `turn_context` names the model. Each reply has an `event_msg` of type
`token_count` whose `last_token_usage` sums to the log's last `total_token_usage` (writer: 2,761,180 input of which
2,679,424 cached, 18,312 output); `total_tokens` is input plus output, so reasoning is within the output. `codex.py`
counts a reply when `total_token_usage` changes, takes the cache out of the input, and weighs for `report` and
`hints` the tool results, the skill listing and `AGENTS.md` of `world_state`. Its price ratios are GPT-5's (cached
input a tenth, output 8): GPT-6's were not checked.
_Rejected:_ `token_usage_record`, a second entry with the same figures (52 of each in the writer's log); matching
the repo by `git.repository_url` (two clones would share their logs); weighing MCP servers and clearing at a
compaction beyond the entry type `compacted` (neither is in the logs read).

## 91. A file is its closest contract's (2026-11-15)

A dev sets `batch-lines` and `risk` for a zone of a large repo with a contract that governs its folder, and for a
module inside it with another. A file both governed counted for two modules: `SIZE the batch changes code of 2
modules` on every batch of the inner one, and two drifts. `drift.closest` now gives each changed file to the contracts
whose governing path is the longest: the inner module is judged alone, on its own settings, and a path two contracts
both name stays in both, as before. For a pathspec with a wildcard, the length is that of its part before the first
one. `test_a_module_inside_another_owns_its_folder`.
_Rejected:_ settings by path in `cordee/config.yml` (a second home for a module's settings, and a nested list in a
flat file); the strictest setting of every contract that governs the file (the inner module could never be looser
than its zone).

## 92. The contracts of a repo that lived before the harness catch up batch by batch (2026-11-15)

Deployed in a large existing repo, the harness had ADOPT's four lines and no way to see what is mapped. `cordee
discover [<folder>]` sums the tracked code by folder with what a contract governs and the prose beside it (0.07 s on
a repo of 285 files), `audit` names the code a batch changes in no module, and `guide/discover.md` says what to write
once (the map, the coding style from what the team enforces, the settings by zone) and what with each task (the
contract of the code a batch is about to change).
_Rejected:_ every contract written at deploy (tokens spent on code nobody touches, and notes that age unread); a
refusal for code in no module (the harness helps, it never locks, and code whose tests say its intent needs none);
a summary written by a model inside the script (no LLM in the harness).

## 93. Cordee is the repo's method, and no other method's skill starts on its own (2026-11-18)

With the BMAD skills installed, a dev answered "ok, go" after `cordee next` named the next roadmap item: the agent
started `bmad-build`, found no `_bmad/` and offered to set BMad up, before the dev said they wanted none and it read the
workflow (field, 2026-11-18). A skill's listing comes with every session and its description matches a bare "go"; the
kit block never said which method the repo follows. It now says so in one house rule, and that a bare "go" means the
next step of the workflow.
_Rejected:_ a list of methods to remove at deploy (skills often live in the dev's home, out of the repo's reach, and
the dev may use them elsewhere); a ban on every skill (a skill for a library or a file format helps a batch).

## 94. A QUIZ.md without a key stops the commit, and no setting quizzes every commit (2026-11-18)

In the field, an agent that ignored the workflow wrote a quiz of its own when the dev asked for one, and the dev
committed it as their own (Kilo Code on Gemma 4 26B, 2026-11-18). Only `cordee key` writes a key, so a `QUIZ.md` with
no key at all was written outside the workflow: the hook stops any commit that changes files while it is there, and
says to ask for the workflow's quiz or to delete it.
_Rejected:_ refusing a `QUIZ.md` whose key is for an earlier state of the batch (decision 61: the human's own fix after
the quiz is their commit); a setting where every commit of code asks a quiz or a `Bypass-Quiz` reason, whoever wrote
it (the human, 2026-11-18, for good: a dev who codes by hand has no reviewer to write one, and without the hook it
stops nothing); a red CI job for agent commits with neither quiz nor reason (CI shows them, the human judges).

## 95. `next` and `brief` install the hooks a clone lacks (2026-11-18)

In the field case of decision 94 the deploy was left half done, and nobody knows whether the hooks were there: without
them a commit runs no gate at all, and `next` only named the hooks out of date and sent to `doctor`. An agent that
skips AGENTS.md still runs `next` or `brief` when the dev asks where the batch stands, so both now write each hook
missing a command of the kit, as `install-hook` does, keep `QUIZ.md` out of git, and print what they wrote. A hook they
cannot write, a shared `core.hooksPath` or a hook manager's, keeps the line to add, never an edit; a `.git` an agent's
sandbox keeps read-only gets a NOTE that the human runs `install-hook`.
_Rejected:_ `audit` installing them too (CI and the reviewer run it, where writing hooks has no place); writing into a
shared `core.hooksPath` (it runs in every repo of the machine).

## 96. CI sums up the quiz of the commits it audits, and never fails on it (2026-11-19)

In the field case of decision 94, an agent that skipped the workflow committed as the human, and CI said nothing:
it replays drift and size only. `audit --range` now ends with a line that counts the commits that would ask a quiz,
by their trailers (quizzed, bypassed with a reason, the human's own, an agent's with neither, as `--no-verify` leaves
it), then names those with no quiz. A long run of "the human's own" on a team that codes with agents is the sign the
reviewer of the merge request looks for.
_Rejected:_ a red job for a commit with no quiz (decision 94: the human judges); a quiz of its own in CI (no reviewer
there); the forges' own summary pages (GitHub's step summary, GitLab's reports), one format per forge for a few lines
the job log already shows.

## 97. `next` and `brief` lead to the first batch until the map is committed (2026-11-19)

In the field on 2026-11-18, after a deploy finished by hand, a new session went straight to a refactor: only step 8 of
the deploy leads to ADOPT or GENESIS, in the deploy's own session, and afterwards `next` said "Nothing to propose".
While `cordee/README.md` at HEAD still holds the template's `# <Project>`, `brief` now names the first batch, ADOPT when
HEAD tracks code besides what deploy writes and a forge's `LICENSE`, GENESIS otherwise, and `next` says it as step 1
when nothing changed. Once the harness is set up, `next` with nothing changed says step 1 too, to agree with the human
on the next change of the roadmap: with the BMAD skills installed, a dev's "ok, go" after "Nothing to propose" started
`bmad-build`.
_Rejected:_ a marker file written by deploy (one more file to keep, when the template's heading already says it); the
commits before the deploy commit as the sign of existing code (a squashed or fresh history has none).

## 98. `deploy` merges the files it can and ends with `doctor` (2026-12-11)

In the field on 2026-11-18, Kilo Code on Gemma 4 26B failed the deploy and left a repo that looked deployed and checked
nothing (`cordee/issues/deploy-without-agent.md`): steps 5 and 6 asked the agent to merge files by hand. `deploy` now
adds the block of `AGENTS.md`, the `@AGENTS.md` line, the line of `.gitattributes` and the `cordee-audit` job to the
repo's own files when they lack them, and puts the deny rules last in the JSON settings: Claude Code's always, since
the template ships `CLAUDE.md`, opencode's, Kilo's and VS Code's only when the repo already has the file. What it
cannot merge safely with the standard library, a JSONC file or the `stages` and `rules` of a GitLab pipeline, it prints
for the agent or the human. It ends with `doctor`, so a half deploy says what is missing.
_Rejected:_ writing the four settings files in every repo (a `.vscode/` or a `kilo.jsonc` where nobody uses them); a
`--tool` option (one more choice to ask, while the next batch adds the step 3 options); a YAML or JSONC parser (a
dependency, against the standard library only) or a guess at their syntax (a broken pipeline or settings file).

## 99. `deploy` takes the settings as options and asks them at a terminal (2026-12-11)

The rest of `cordee/issues/deploy-without-agent.md`: the agent's step 3 asked through the tool's question prompt, which
Kilo Code on Gemma 4 26B called with wrong arguments, then had to write `cordee/config.yml` and run `install-hook` for
the ledger. `deploy` now takes `--tokens`, `--batch-lines`, `--risk`, `--review-wait-hours` and `--abandoned-days`,
refuses a wrong value before it copies anything, and writes each on the line of its key, commented or not, before it
installs the hooks. On a first deploy at a terminal it asks the settings no option gave, so a human deploys with two
commands and no agent; the agent asks in plain text and passes the answers as options. `doctor` prints a NOTE for
`_bmad/`, `.bmad-core/` or a skill under `.claude/skills/`: AGENTS.md keeps agents off another method, but the human
should know it is there, and `deploy` shows it since it ends with `doctor`.
_Rejected:_ asking at each run or without a terminal (an upgrade would ask again, an agent would hang on the prompt);
options for the lists `sensitive`, `not-code` and `agent-emails` (much command-line syntax for a rare setting, edited
in the file); a YAML parser (a dependency, when the kit writes the file and a line replacement is enough); the NOTE
in `deploy` as well (printed twice, since `deploy` ends with `doctor`).

## 100. The README says what holds against an agent that ignores `AGENTS.md`, the warning what to do (2026-12-11)

The rest of the field case of decision 94: the gate only knows an agent's batch from what the agent writes, so a model
that skips `AGENTS.md` commits as the human, with no quiz. The README now says so among what Cordee does not do, with
what still holds (the hooks, `next` and `brief` installing them, CI) and what the human can do: add `Agent-Assisted:
yes` to the message themselves, or list their tool's address in `agent-emails`. Where the hook already warns a human's
own commit on drift or size, its line now says nothing marks the commit as an agent's and, if one wrote it, to add
`Agent-Assisted: yes` and ask for its quiz.
_Rejected:_ a note on every unmarked commit that changes code with no warning (a dev who codes by hand would read it at
each commit, as decision 94 refused to quiz them all); telling an agent from its logs (cockpit, ledger) at commit time
(a guess, and only with `tokens: true`); anything new in CI or in `brief` (decisions 95 and 96 did it).

## 101. opencode and Kilo Code find their sessions in the repo or a folder of it, whatever the path's form (2026-12-11)

In the first field use on Windows, the ledger found no opencode session after three agent commits. The reader kept a
session whose folder equals, in SQL, the path of `git rev-parse --show-toplevel` (`C:/Users/...`), while opencode
writes the folder as Windows does (`C:\Users\...`, maybe in another case), and a session started in a folder of the
repo missed as well. The window stays filtered in SQL; the folder is now compared in Python by `below()`, moved from
the Codex reader to `harness/logs` so that Codex, opencode and Kilo Code share it. A session started in a worktree has
that worktree's folder, which is the toplevel the ledger passes when that worktree commits. Not checked against a real
Windows base: none here.
_Rejected:_ normalizing in SQL with `replace` and `lower` (whether case counts depends on the system, which Python
knows); reading `git worktree list` in the reader to find the clone's other worktrees (a reader only knows the path it
is given); a third copy of the comparison; `below()` for Copilot too (it reads the `gitRoot`, the very repo, so it keeps
an equality).

## 102. Each module's tests in a file of its own, starting with quiz (2026-12-11)

`test/run` was governed by checks alone, so a batch that changed `quiz.py` with its test touched two modules: a SIZE
refusal, or `Spec-Unchanged(checks)` each time (issue split-test-run). The tests the quiz contract links move,
unchanged, to `test/quiz`, which that contract governs, as `test/ledger` and `test/cockpit` already are; brief and
contracts followed in batches of their own, to `test/brief` and `test/contracts`. Each file stands alone, with a copy
of the helpers its tests use. A test two contracts link goes with its main subject: the one on `touched` before the
first commit stays in `test/run`, those on `learn` and on the quiz's form go to `test/quiz`. `AGENTS.md` and the README
name the suites as the files of `test/`, so that a new suite only adds a step to CI.
_Rejected:_ a shared `test/lib` sourced by every suite (governed by a single module, it would bring the issue back at
each change of a helper); the three modules in one batch (too large to read and quiz); a loop over `test/` in CI (one
step per suite says which one failed).

## 103. The proposed message goes with the commit that took it (2026-12-12)

`.git/cordee/message`, written at step 5 of COMPILE, outlived the commit, and `brief` judged it stale only when its
mtime was older than the last commit's time: a commit in the same second, frequent with `risk: none` or `Bypass-Quiz`
where no quiz is written, let the previous batch's message pass for the next one's (issue clean-message-file). The
`post-commit` hook, through `cordee committed`, now deletes it: that hook runs only once the commit is made, even with
`--no-verify`, so a commit the `commit-msg` hook refuses keeps its message and the human reruns the same
`git commit -F`. It deletes without checking that the commit came from this message: after a commit, the index the
message described is committed, and a partial commit or a `git reset --soft HEAD^` calls for a new message, which
`next` asks for at step 5 when the file is missing. The mtime test of `brief.step_left` stays, as the net of a clone
without the `post-commit` hook.
_Rejected:_ deleting in `journal.committed()`, as the issue proposed (it also runs at the start of the `commit-msg`
hook, of `audit`, `fingerprint` and `brief`, before the commit exists, so it would take the message of a commit the
hook then refuses, and it returns at once when there is no quiz, the very case of the issue); `<=` in
`brief.step_left` in this batch (a second module, and it would judge stale a message written in the second after a
commit); comparing the message with HEAD's (the hook's trailers and git's cleanup change it).

## 104. A See line ignores the blanks around its places and refuses an inverted range (2026-12-12)

`quiz.questions()` kept a trailing blank of the `See` line, so `See a.py:4 ` failed on a line that looks right, and
`shape()` let `a.py:20-10` through with its first line after its last (issue quiz-see-whitespace). The line and each
of its places are now stripped of spaces and tabs, so `a.py:4 , b.py:5` passes too, and `shape()` refuses an inverted
range with a message that names it. The check sits in `shape()`, which reads the first and last lines and serves both
the hook and `learn --audit`.
_Rejected:_ the check in `form()` alone, as the issue proposed (`learn --audit` would let the same range through);
putting an inverted range back in order in silence (it is most likely a typo on one number, and turning it around
could cite other lines than the reviewer meant).

## 105. A tokens value other than true or false stops the command (2026-12-12)

`hooks.tokens_on()` read `tokens: yes`, `tokens: True` or `tokens: on` as `false` without a word, where the other
settings of `cordee/config.yml` stop on a wrong value (issue tokens-config-validation). It now stops with
`ERROR cordee/config.yml: tokens is yes. Write true or false.`, as `risk` does; an absent key stays `false`.
`install-hook` (through `active_hooks()`, before it writes a hook), `doctor`, `hints`, and `brief` and `next` (which
look for missing hooks) all go through it, and the comment in `config.yml` says to run `install-hook` after
changing it: that is where the dev sees the error.
_Rejected:_ the check in `contracts.py`, as the issue also proposed (`tokens` is no contract setting, and it would
spread the check over a second module); checking it in the `commit-msg` hook too (that hook does not read `tokens`);
accepting `yes`, `on` or `True` as synonyms (a second dialect to keep up, and `deploy --tokens` already takes only
`true` and `false`).

## 106. Claude Code's usage skips a log not written to since the window started (2026-12-12)

`claude_code.usage()` opened and read every log of the repo's folder on each commit under `tokens: true`, through the
ledger's `post-commit`: 221 logs (147 MB) took over 640 ms, for replies none of them held in the window (issue
claude-logs-mtime). It now skips a log whose mtime is before the window's start, as Codex's reader does: a file last
written before `start` holds no entry dated after it. `calls()` still reads every log, to know which MCP servers and
plugins were called in the window or not. Decision 72 refused the mtime to tell whether a log has entries in the
window; here it only skips the logs that can hold none, which does not go against it.
_Rejected:_ the skip in `logs()` for every caller, as Codex has it (`calls()` would skip the old logs too, and a server
called only before the window would turn "never called" in `hints`); a cache of mtimes or offsets between two
commits (a state to keep, for a gain the skip already gives).

## 107. The place of the right box is drawn at random, and nothing checks it (2026-12-12)

`audit` and `learn --audit` noted "the right answer is box B every time, vary it", and the workflow asked the reviewer
to change the box from one question to the next. Reviewers then avoided repeating a letter, and two answers gave the
third by elimination (issue random-quiz-answers). The note goes, and so does `batch.ranks`, which only it read. The
reviewer now draws each right box at random, independently of the other questions, with `echo $((RANDOM % 3))` for three
boxes (an agent does not draw at random in its head): `A A A` is a quiz like any other.
_Rejected:_ warning on other patterns (all different, the run A B C): a pattern forbidden makes another one to avoid,
and on three questions a draw has no pattern to check; a command that shuffles the boxes of `QUIZ.md` and rewrites the
key (it would touch the key, which the first issue of the roadmap changes, and a draw by the reviewer is enough).

## 108. The quiz key holds each right letter hashed (2026-12-12)

The key kept each right letter in clear (`A Because of A.`): a `cat` of it, by a distracted human or a tool that reads
`.git/`, gave every answer without reading the diff (issue hashed-quiz-key). `key` and `learn --key` still take the
letters, and write in their place the SHA-256 of the fingerprint, the question's number and the letter; grading hashes
the ticked box the same way. The hint stays in clear: `feedback` copies it into `QUIZ.md`. A `-`, or a letter past D,
stays as written, and a hash that matches none of the boxes reads as no right box. A key with a letter in clear is
refused, with the command to send it again to: a clone mid-quiz when it upgrades resends one key. This replaces
decision 10 on hashed answers. The hash keeps out a casual or automatic read, not an agent set on cheating: four letters
to try take a script.
_Rejected:_ an HMAC with a secret (where to keep it that the agent cannot read?); reading both formats (an old key would
keep its letters in clear for as long as nobody resends it).

## 109. The quiz is off, feedback or a gate, set by the repo or a module (2026-12-12)

A team wants its agents to deliver with no quiz, then a quiz that only gives feedback, before a gate (change
zoom-cursor). `quiz` in `cordee/config.yml` or a contract is `gate` by default, as before. At `feedback`, a wrong answer
gets its block in `QUIZ.md` and its hint printed by the hook, since `QUIZ.md` goes once the commit is made, and the
commit goes on with `Quiz: feedback 2/3`; a batch without `QUIZ.md` is still refused, the reviewer writes one. At `off`,
the batch is judged as at risk none: no quiz asked, `next` says to hand off, CI does not count it among the batches
without a quiz, and a quiz written anyway is graded. No trailer marks it: each check reads the setting in the tree. A
batch takes the strictest setting of the modules it changes, in the parent and in the batch, so that it never lowers
its own quiz, and the repo's for code in no module, as for risk. Another value stops every commit, like risk.
_Rejected:_ the first module's setting, or a mean (a sensitive module would lose its gate in a batch that touches
another); a `Quiz-Off` trailer (it restates the tree); keeping `QUIZ.md` after a feedback commit so that the dev can
flag the wrong answers (the journal changes, in the quiz module: a batch of its own if wanted).

## 110. Each quiz question names its level, and the batch's impact sets which levels it asks (2026-12-12)

A quiz asked about the code whatever the batch touched, and its depth followed the line count (change zoom-cursor).
Each `See` line now starts with `code`, `contract` or `map`, and `audit` and the hook check, without an LLM, that the
question cites what its level names and that the quiz asks what the batch calls for: one `code` question on any
sensitive or `risk: high` file of code it changes, a `contract` question when a contract's criteria change (its `- `
lines past the front matter) or another module `depends` on one it changes, a `map` question when it adds a module, a
`depends` link or a table row of `cordee/README.md`. Otherwise nothing is checked: the workflow tells the reviewer that
one `contract` or `map` question is enough. A contract and the map may be cited unchanged, so that a question can ask
the promise a batch keeps. The trailer counts the levels, a level at 0 left out: `Quiz: 3/3, code 1 contract 2,
covers 2/7`, and `Quiz: feedback 1/3, code 3`. A sensitive Markdown file asks no `code` question: the kit's list holds
the contracts and the workflow, and nearly every batch changes a contract.
_Rejected:_ a `Level:` line of its own (the level says what the `See` line cites, so it sits on it); a `code` question
per sensitive file (below high risk a quiz has at most three questions, and at high risk every hunk is cited already);
requiring a `contract` or `map` question on every other batch (a reviewer may still ask about the code there); a `code`
question on sensitive Markdown; reading `depends` written one entry per line (every contract writes it in brackets).

## 111. Size warns, impact gates (2026-12-12)

Narrows decision 9 (change zoom-cursor): over `batch-lines`, an agent batch gets a note that says it goes on, and SIZE
only when it changes sensitive code, code of a module at `risk: high`, or code in no module in a repo at high risk;
there the 5% margin and `Large-Batch: <reason>` stay as they were. In this repo, 20 of 150 commits carry `Large-Batch`,
and 5 of them change sensitive code: the other 15 bought a trailer, not a safer read. Sensitive Markdown does not gate,
as in decision 110: the kit's list holds the contracts, and nearly every batch changes one. The one-module limit is
unchanged. _Rejected:_ a higher `batch-lines` (it moves the squeeze, decision 9); counting sensitive Markdown (every
batch would gate again); gating on the quiz setting instead of risk (a module at `quiz: off` can still be sensitive); a
note over several lines (a note never blocks and stays one line).

## 112. The map is printed, never written (2026-12-12)

Part of the zoom cursor: `cordee map` prints a Mermaid graph of the modules from each contract's `governs` and
`depends`, and writes nothing; the dev pastes it into `cordee/README.md` if they want it there. `audit` notes, on one
line, a contract whose `depends` changed while `cordee/README.md` did not. A note, not a finding: the map may already
say it. A `depends` that names no module is left out of the graph. _Rejected:_ writing the graph into the README (a
command that edits a file the human curates by hand); a finding that blocks (the map is gold but a hand-written table
may be right already); an LLM drawing the map (the contracts already hold what it needs).

## 113. A quiz hint asks for a check before a rule (2026-12-12)

Part of the zoom cursor: when `cordee hints` names a module flagged twice, it asks the agent for a test or a lint rule
first, and a line of prose only when no check can say it: a check keeps holding when nobody reads the prose. The check
the human accepts is a batch like any other, with a `From-Quiz: <module>` trailer that the agent or the human writes.
No check reads it: `audit` already lets unknown trailers through, and a wrong module name costs nothing but a line of
history. _Rejected:_ writing the trailer automatically (nothing knows which batch answers the hint); checking that the
module exists (`Spec-Unchanged` does because it spares a check, this one spares none); a trailer that lifts the size
or drift checks for such a batch (a check from the quiz is code like any other).

## 114. The format guard looks for the skill listing (2026-12-12)

Decision 72 left the attachments out. Measured on 194 Claude Code logs of this machine with replies, 177 hold a
`skill_listing`; the 17 others are logs with replies and none, some of them long, so the guard looks at all the logs the reader reads, not one: replies in
the window and no listing in any log means the attachment was probably renamed, and `report` and `hints` note it as
they note the other two cases, never block. `mcp_instructions_delta` and `hook_additional_context` stay out: a repo
with no MCP server or no hook never sends them, so their absence proves nothing.
_Rejected:_ the same note for those two (it would fire on every repo without a server or a hook); a listing required
in each log (17 of 194 have none); the guard for the other tools (they send no such list).

## 115. The MCP hint names the servers the latest session lists (2026-12-12)

`hints` summed the logs of the whole window, so a server the dev denied afterwards was still named until the window
moved past it (seen on 2026-11-15). The latest session is the writer log with the most recent entry in the window, and
a server counts if a `mcp_instructions_delta` of that log added it and none removed it. An older session still weighs
in the sums, but a server it alone lists is neither named nor counted in the hint's cost. A latest log with no delta,
resumed or opened with no server, lists none, so the hint stays quiet: simpler than guessing which older log to trust.
Tools that do not say (Codex and the other readers) keep naming from the whole window.
_Rejected:_ the settings files (`.claude/settings.local.json` is Claude Code's, the kit would read a tool's private
format a second time); a delay before a cut server drops out (the dev reads a hint already applied); falling back to
the previous log when the latest has no delta (it brings the stale hint back after a cut of every server).

## 116. A feedback quiz leaves no score in the history (2026-12-14)

At `quiz: feedback` the hook wrote `Quiz: feedback 2/3`: how many answers a dev got right, in a commit pushed under
their name, which the workflow itself rules out ("a fact about the code, never about the dev"). Before a wider rollout,
a per-person result in a shared history is a matter for staff representatives, and it teaches nothing the hint on the
dev's machine does not. The trailer is now `Quiz: feedback`, with the levels and the coverage; the hint, the block and
the journal stay on the machine. At `gate`, `Quiz: 3/3` stays: a wrong answer refuses the commit, so the count is
always full and says what the batch asked, not how the dev did. `QUIZZED` reads both forms, so CI replay and amends
still tell a quizzed batch.
_Rejected:_ no trailer at `feedback` (CI replay and amends read it to tell a quizzed batch from an unquizzed one); the
score in a git note that is never pushed (one more ref to keep local, for a number nobody else needs); dropping `n/n`
at `gate` too (4.2 history and its readers use it, and it holds no score).

## 117. 4.x is frozen at 4.3.0; 5.0 starts from a clean tree on main (2026-12-14)

4.x asks for module contracts, a quiz at the commit and logs read from six tools: too much to keep up for one
maintainer, and too slow for teams just starting with agents. 4.3.0 ships what was done (quiz off, feedback or gate,
levels by impact, no score in the history) and the line stops there: branch `v4`, no fix, open issues kept as known
limits in `cordee/roadmap.md`. The deploy and upgrade guides now take the highest `v4` tag, so a 4.x repo never
fetches 5.0, which keeps no file in the repo and is not an upgrade path. 5.0 grows on `main` in the same repository,
from a clean tree.
_Rejected:_ a new repository (it loses the URL already shared); rewriting history (nothing pushed needed undoing);
fixing the open issues first (each would reopen the line); an upgrade path to 5.0 (nothing of 4.x lives on in a 5.0
repo).

## 118. `cordee install` links, and only into skill folders that exist (2026-12-15)

`cordee install` links `bin/cordee` into `~/.local/bin` and `skills/rope` into `~/.claude/skills` (Claude Code) and
`~/.agents/skills` (Codex; its `~/.codex/skills` is deprecated), each only if the folder is already there. Links, not
copies: a `git pull` in the clone updates the command and the skill at once. A real file in the way is left alone and
named; a link of ours is replaced, so running install twice is harmless. The skill's Where heading is no longer the
model's to write: `measure` keeps the batch's files in `pending.json` and `check` prints `Where: <zones> (<files>)`
before the card, as section 7 of the rope spec asks.
_Rejected:_ copying the files (a stale skill after each pull); creating missing skill folders (it would turn on skills
for a tool the human does not use); `~/.codex/skills` (deprecated by Codex); asking the reviewer to write Where (the
spec says the harness computes it).

## 119. Install finds the agents: Copilot, opencode, Cursor and agy too (2026-12-15)

5.0 is for any dev, on at least Claude Code, Codex, GitHub Copilot, opencode, Cursor and the Antigravity CLI (`agy`),
not only on the maintainer's two. Copilot (CLI 1.0.11 and VS Code), opencode and Cursor all read `~/.agents/skills`,
like Codex, so one link serves the four. agy reads `~/.gemini/config/skills`, shared with the Antigravity app, not
`~/.agents/skills`. A dev with only one of these agents has no `~/.agents/skills` yet, and decision 118 linked only into
folders that exist. `cordee install` now picks the folders by the agents it finds in the home folder, and creates them:
`~/.claude/skills` when `~/.claude` exists; `~/.agents/skills` when it exists or when `~/.codex`, `~/.copilot`,
`~/.config/opencode` or `~/.cursor` does; `~/.gemini/config/skills` when `~/.gemini/config`, `~/.gemini/antigravity` or
`~/.gemini/antigravity-cli` does. With no agent found, it says so.
_Rejected:_ one folder per tool (`~/.copilot/skills`, `~/.cursor/skills`, `~/.config/opencode/skills`: opencode and
Cursor would list the skill twice for nothing; Cursor's menu lists only `~/.cursor/skills`, but the agent loads the
skill either way); `~/.gemini` alone as the sign of agy (Gemini CLI uses it and does not read that folder);
finding agents on the PATH (an IDE such as Cursor or Copilot in VS Code may have no command); creating every skill
folder (it turns on a skill for a tool the dev does not use).

## 120. Copilot gets `~/.copilot/skills`, the folder VS Code reads (2026-12-16)

Decision 119 took `~/.agents/skills` for Copilot from its CLI. In VS Code, Copilot's harness reads personal skills
only from `~/.copilot/skills`; `~/.agents/skills` is read by VS Code's Local sessions alone, deprecated and due to go
in February 2027 (VS Code's agent skills reference, read 2026-12-16). The CLI reads both `~/.copilot/skills` and
`~/.agents/skills` (GitHub's Copilot CLI docs). So a dev on Copilot in the VS Code sidebar never saw the skill.
`~/.copilot` now signs `~/.copilot/skills` instead of `~/.agents/skills`: one link serves the CLI and VS Code. Not
checked in a real VS Code.
_Rejected:_ linking into both folders for Copilot (the CLI would list the skill twice); keeping `~/.agents/skills`
for Copilot (VS Code drops it in February 2027).

## 121. 5.0 runs on Windows, still in Python (2026-12-16)

5.0 is for any dev, Windows included (decision 119), and nothing past `git clone` worked there: Windows runs no
shebang, a symlink needs developer mode or admin, git gives `C:/...` paths that `os.path` turned into backslashes (the
zone of a dive came out wrong), `Popen` finds `code.exe` but not the `code.cmd` VS Code puts on the PATH, and the skill
piped the intent through `printf`, which PowerShell lacks (Codex and Copilot run PowerShell on Windows, Claude Code
runs Git Bash). On Windows, `cordee install` now writes two launchers into `~/.local/bin`, `cordee.cmd` (in the OEM
code page, which cmd reads) and `cordee` for Git Bash, each trying `py -3`, then `python`, then `python3`, with
`-X utf8`; it makes junctions for the skill. Linux and macOS keep the symlinks. Dives are cited as the toplevel plus
`/` plus git's path, See lines take any absolute path and quiz links use `/` (a `file:///` link when the repo sits
on another drive than `~/.cordee`, which has no relative path to it), the editor's command goes through
`shutil.which`, and `cordee rope intent '<intent>'` takes the intent as arguments, in single quotes so that sh and
PowerShell expand neither `$` nor backticks; stdin stays the fallback. CI runs the suite on ubuntu, macos and windows
with Python 3.10: no Windows machine here, so it is the only proof.
_Rejected:_ symlinks on Windows (they need developer mode or admin, which most devs lack); copies of the skill (stale
after a pull, as in 118); Git Bash only (Codex and Copilot run PowerShell).
Not decided: a Go rewrite. It would drop the launchers and the Python install, not the path, link, skill and CI work,
and it would add a release pipeline and lose updates by `git pull`. To revisit if the field shows that a missing
Python is what stops devs.

## 122. A batch's zones are those of its code (2026-12-16)

The final review of 5.0 found that a batch of code plus its test (`src/billing/inv.py` and `tests/test_inv.py`)
touched two zones, and `tests` started `taut` forever: familiarity counts only code, so no commit ever made a dev
familiar with a zone of tests or docs. The batch went over budget and the brake fired on the most common batch shape.
Now the zones of a batch, for budget, tension and start records, come from its code files only, and from all its
files when it holds no code. Dives are drawn from hunks in those zones.
_Rejected:_ counting tests and docs toward familiarity (a dev who only writes tests in a zone does not hold its code);
treating a zone without code as familiar (it would still count toward the number of zones touched).

## 123. Every agent's instruction files are sensitive, and a sensitive file counts as code (2026-12-16)

The final review of 5.0 found that the sensitive list knew only Claude Code's and Codex's files, while 5.0 supports
Copilot, Cursor and Antigravity too (decision 119). Their instruction files, all Markdown, counted as docs, so a batch
of them alone was L0, against section 4 of the rope spec. The list now adds, from each tool's docs read on
2026-12-16: `GEMINI.md` at any depth (Antigravity, Copilot's coding agent), `.github/copilot-instructions.md` and
`.github/instructions/`, `prompts/`, `agents/`, `skills/` (Copilot), `.cursor/` and `.cursorrules` (Cursor), `.agent/`
(Antigravity's legacy name of `.agents/`) and `.gemini/` (where Antigravity finds a personal customization folder).
A security review found a second hole, from decision 122: a sensitive Markdown file was a doc, so beside code its zone
left the batch and its hunks could no longer be drawn for a dive, though they weigh the most. A sensitive file now
counts as code for zones, dives and familiarity: a dev who edited `.claude/skills` is familiar with it, or that zone
would start `taut` forever, the defect 122 fixed. A sensitive Markdown file alone still gives L1, not L2: section 4
asks L2 for sensitive code only, as 4.x asked no code question on sensitive Markdown.
_Rejected:_ the whole `.github/` folder (issue templates and funding files steer no agent); Antigravity's other legacy
names `_agents/` and `_agent/` (rare, and a project may own such a folder); counting a sensitive file's lines toward
the 400 lines of code (the net is about the size of the code to read).

## 124. Dives land on code, never on a deleted file (2026-12-16)

The final review of 5.0 found that dives were drawn from every hunk of the batch's zones: with `-U0` each changed
line of a README or a lock file is a hunk, so a dive could ask a line-level question on prose or on a lock file,
against section 6 of the rope spec. Dives are now drawn from the hunks of code files, as `zones.is_code` tells them,
so sensitive files stay in (decision 123); a batch without code draws from all its hunks, the same fallback as its
zones (decision 122), so a batch of tests alone still gets its dive. A deleted file gives no hunk: its path no longer
opens and a whole file is no line-level question; its removal is the high question's matter. A hunk that only
deletes, in a file that stays, is kept and cited at the line next to the gap: "what breaks if this line goes" is the
dive's own question, and leaving deletions out would let the agent steer dives away from a guard it removed.
_Rejected:_ leaving out every hunk that only deletes (a removed check would escape the dive); citing a deleted file
by its old path (the quiz link would open nothing).

## 125. The intent waits for the pending quiz, and lasts one batch (2026-12-16)

The final review of 5.0 found that `cordee rope intent`, step 1 of the skill, ran before the pending-quiz check of
step 2: the next request's intent overwrote `intent.md`, which the waiting quiz cites in its `See` lines. And
`intent.md` was never cleared, so an agent that forgot to save the intent handed the reviewer the previous batch's.
`cordee rope intent` now stops with exit 2, as every command but `check`, `answer`, `seal`, `tag`, `skip`, `diff`
and `review` does, while a quiz or a draft waits. The skill runs `cordee rope <zones>` first, so the agent meets the
check on the command whose exit 2 it explains, before it distills an intent for nothing. `intent.md` lasts until the
batch's quiz is graded or skipped, or until a measure ends at L0, the three ends of a batch. A measure above L0
without it writes nothing and says to save the intent, then measure again; after a `retry-batch` the agent saves it
again, with the human's note in it.
_Rejected:_ only swapping the steps in the skill (an agent that saves the intent first still overwrites it, and the
skill is read by six different agents); clearing `intent.md` at `cordee rope` start (an agent that saves the intent
first would lose it at once); checking the intent at seal (the reviewer has already written the quiz from it).

## 126. Only the human's terminal answers the quiz (2026-12-16)

The final review of 5.0 found that an agent could run `cordee rope answer`, and the pending-quiz message told it to.
With no terminal on standard input, every question went into the agent's output, all were graded as "no box ticked",
journaled as wrong, and the quiz was deleted. `answer` now refuses when standard input is not a terminal, before it
prints or grades anything, and tells that the human runs it in their own terminal. On Windows, `os.isatty` is also
true for the NUL device, which an agent's tool may hand as standard input, so only a console counts there, or the
named pipe Git Bash's mintty gives native programs when its pseudo console option is off. The pending-quiz message
and the skill now ask the human to run `answer` or `skip`, and tell the agent to do nothing else. The check guards
against an agent's mistake, such as running the command a message named, not against a hostile agent, which could
hand `answer` a pseudo terminal or tick `quiz.md` itself. The mintty pipe is matched on its whole name, as the MSYS2
and Cygwin runtimes write it (`fhandler/pipe.cc`, `fhandler/pty.cc`): `\msys-` or `\cygwin-`, the 16 hex digits of
the installation key, `-pty<N>-from-master` or `-to-master`, with the `-nat` suffix of the pipes newer runtimes hand
native programs.
_Rejected:_ an environment variable to force terminal mode in tests (an agent would set it too); refusing only on
Unix and trusting `os.isatty` on Windows (NUL passes, and mintty users could not answer).

## 127. `cordee rope <zones>` gives each path its zone, and refuses a word that is no path (2026-12-16)

The final review of 5.0 found that the zones passed to `cordee rope` were taken as written: `src/billing/`,
`src/billing/inv.py`, a typo of a command (`mesure`) or `help` each became a zone never seen in the journal, so
`taut`, exit 0: a false brake. Each argument now gives the zone `measure` would compute for it: the trailing slash and
a `./` prefix go, a backslash reads as a slash, a file counts as its folder's zone, at the configured depth. As at
measure (decision 122), a zone of tests or docs alone does not count, unless no argument holds code. An argument that
is not a file or folder of the repo and has no slash is refused, with the list of commands, since it is more likely a
typo than a zone; a zone still to create is written as a path (`src/export/`) and is accepted. A path outside the repo
is refused. With arguments, `cordee rope` now also prints the taut zones, passed ones included, as the spec and the
skill said.
_Rejected:_ refusing every path that does not exist yet (an agent that creates a module could not ask its budget);
accepting a new zone only when its parent folder exists (a typo inside `src/` would pass anyway); printing only the
budget line with arguments and fixing the skill instead (the spec's loop names both, and the agent needs the taut
zones to know where to announce the batch).

## 128. The next `cordee rope` hands the human's tags to the agent (2026-12-16)

The final review of 5.0 found that tags never reached the agent: the `retry-batch` and `tune-harness` lines printed
only in the human's terminal, at `check`, `answer` or `tag`, so the spec's "on the second occurrence, the agent
proposes" needed the human to relay it. `cordee rope`, with or without zones, now prints after its usual lines the
`retry-batch` and `tune-harness` tags of the last graded batch with the human's words and what to do, a
`tune-harness` with the earlier ones of its zones. Each tag is printed once: the workspace file `relayed` keeps the
journal time of the last one printed. `unclear-question` stays out, it is for the reviewer, not the agent. Nothing
of the quiz, its answers or the card is printed.
_Rejected:_ printing them from `measure` (the batch is already written); printing every tag since the last mark,
whatever its batch (an older batch's retry has been dealt with or dropped by then); a flag in `last.json` (one flag
cannot tell a tag added after the agent's last start from one it saw).

## 129. `check` never grades an unsaved quiz (2026-12-16)

The final review of 5.0 left one point to the owner: in VS Code, which does not save on its own, a human who ticked
`quiz.md` and ran `cordee rope check` before saving had every question graded wrong, the zone tightened and the quiz
deleted. The owner ruled that `check` must not lose an unsaved quiz. Since "I don't know" is always a box, a question
with no box ticked is never a choice: `check` now refuses when one is left empty, before it grades or journals
anything, keeps the quiz, the key and the card, and prints "Save quiz.md in your editor, then run cordee rope check
again." v4 refused the same way. The quiz's instruction line now says to save. After grading, the graded quiz is kept as
`last-quiz.md`, as the card goes to `last-card.md`, so the human can read again what they ticked. `answer` is
unchanged: it ticks the boxes itself and asks each question again after a bad reply, three times at most, so an empty
question there is a reply never given and still counts as wrong. This replaces, for `check`, the rulings of the 5.0
plan's Tasks 8 and 10 that "no box ticked" counts as wrong. Two boxes ticked, or a damaged question, still count as
wrong: they come from a saved file.
_Rejected:_ a post-commit hook that grades at commit time (the spec installs no git hook, a global `core.hooksPath`
masks them); storing `quiz.md`'s hash at seal to refuse a quiz unchanged since then (a sealed quiz has no box
ticked, so the rule above already refuses it); refusing in `answer` too (it writes `quiz.md` itself, nothing is left
unsaved, and the owner kept its three tries).

## 130. `measure` waits for the graded batch's commit (2026-12-16)

The final review of 5.0 found that the batch is the working tree against HEAD, so a graded batch the human has not
committed yet is quizzed again with the next one. `measure` now refuses, before it writes anything, with "Commit the
previous batch first, then run cordee rope measure again." when the last graded batch is still there: some file of
`last.json` still differs from HEAD, and HEAD is still the commit that batch was measured on (`measure` now records
it as `head`). The HEAD test is needed: once the batch is committed, the next one often touches the same files, and
those differ from the new HEAD for good reason. After a `retry-batch` tag on that batch, the agent fixes the same
files on purpose and the human may ask for a new measure: the journal's tag on `last.json`'s batch tells that case
apart, and `measure` goes on. A skipped batch writes no `last.json`, so the check still looks at the last graded
one: the skipped batch was never quizzed, and quizzing it with the next one is fine. A `last.json` written before
this decision has no `head`: it is refused only in a repo with no commit yet. This is a mitigation: untracked files
the human keeps around still join every batch, and a batch the human threw away whose files the agent touches again
is refused unless the human tagged it `retry-batch`. The real fix, a baseline recorded at `cordee rope`, is left to
the owner.
_Rejected:_ refusing as soon as a file of `last.json` differs from HEAD (it refuses every batch that goes on in the
same files after a commit); comparing commit times with `graded_at` (a rebase or an amend moves them); a baseline
recorded at `cordee rope` (a design change, for the owner); writing `last.json` at skip (a skipped batch was never
graded, so nothing would be quizzed twice).

## 131. The dive draw is seeded with the batch and a workspace salt (2026-12-16)

The final review of 5.0 found that each `measure` drew again whether a dive comes and where: an agent that measures
the same batch again and again can wait for the draw it likes, or for none. `measure` now seeds its draw with the
batch id (the hash of the batch's diff, as `diff.batch_id` gives it) and a salt: 16 random bytes, written in hex to
`salt` in the workspace the first time `measure` needs it, never in the repo. The same batch then always gets the
same draw; only a change to the code draws again. The salt keeps the draw from being computed off the diff alone by
anyone who reads the repo. It is a brake, not a lock: an agent that reads `~/.cordee` can still compute the draw.
_Rejected:_ the batch id alone (anyone could compute the draw from the diff, before writing it); a salt in the repo
(nothing is written in the repo); storing the first draw of each batch (one more file to keep, for the same result).

## 132. A batch committed without its quiz counts as skipped (2026-12-16)

The final review of 5.0 found that a batch measured above L0 but never sealed left no trace: `review` did not count it
as a skip, and a later measure ending at L0 left its `pending.json` behind. `measure` now starts by dropping an
earlier `pending.json` (a sealed one never gets there: a waiting quiz stops `measure` first). When HEAD has moved
since that measure, its batch was committed without its quiz: `measure` journals a `skip` for it, as
`cordee rope skip` would, so `review` counts it and the zone's next batch goes to L2. When HEAD has not moved, the
batch was only measured again or changed, and nothing is journaled.
_Rejected:_ journaling every measure and counting those never graded (a batch measured, fixed and measured again
would count as several skips); a new journal kind that `review` counts but that leaves the next batch alone (the
human did not answer, which is what a skip means for the brake).

## 133. The quiz key is a brake, not a lock (2026-12-16)

The final review of 5.0 left one point to the owner: the key falls to three sha256 tries, since its first line is the
batch's fingerprint, the code that hashes a letter is readable, and a question has three letters. The owner ruled
that the key is a brake, not a lock: it is hashed so that a glance at `key`, by the human or in an agent's output,
does not give the right box away, and no stronger protection is wanted. An agent that wants the answers can read the
draft before seal or ask its reviewer anyway, and the rope checks no one (spec section 1).
_Rejected:_ a secret out of the workspace, or encryption (the agent runs as the same user as the grader and reads
every file it reads); a plain key (the right box would show at a glance).

## 134. `seal` says how to open the quiz when `$EDITOR` may need a terminal (2026-12-16)

The final review of 5.0 found that a terminal `$EDITOR` (vim, nano) exits at once when `seal` launches it: `seal`
runs in the agent's tool, which has no terminal. When no setting tells the editor in use (`CORDEE_EDITOR`, VS Code's
or a JetBrains terminal), `seal` still launches `$VISUAL` or `$EDITOR`, then prints "If vim did not open it, the
human runs vim <quiz.md>, or cordee rope answer, in their own terminal." with the editor and path filled in.
_Rejected:_ a list of terminal editors (it never ends, and `emacs` is both); not launching `$EDITOR` (a graphical
one, as `gvim` or `subl`, opens fine); waiting to see whether the editor exits at once (a GUI editor's command can
exit at once too, once it hands the file to a running window).

## 135. A sandboxed agent writes `~/.cordee` through its own settings (2026-12-16)

Codex, Antigravity, and Claude Code or Cursor with their sandbox on, let an agent write only its working tree and a
temp folder, so `cordee rope` fails there. A design gave the agent no right at all on `~/.cordee`: every read and
write through `cordee` itself, one command let out of each agent's sandbox, the human's commands locked to a human
terminal. The docs killed it: Claude Code and Codex keep a command in the sandbox as soon as it reads a heredoc or a
redirection, and Copilot lets no single command out. It also guarded against an agent cheating on its human's own
journal, a threat decision 133 already turned down for the quiz key: the rope is a brake, not a lock. So the human
gives the agent's sandbox `~/.cordee` as a writable folder, in that agent's settings; the README says how for Claude
Code and Codex.
_Rejected:_ the one-command escape per agent (broken by heredocs, missing in Copilot, five settings files to wire);
an `inbox/` folder as the only grant (Copilot's sandbox denies reads too, and the agent's commands read the journal);
state in the repo's `.git/` (Codex keeps it read-only, and 5.0 writes nothing in the repo).

## 136. 5.0 is rules, rope and bill, for developers first; no new per-agent code (2026-12-16)

After 28 commits and no batch driven by a real agent, the owner stopped the drift: six agents, a sandbox redesign and
a round of static fixes, all before the rope had met the field. 5.0 now has three parts (`docs/cordee-5.md`): rules,
the human's corrections ripening from local notes (bronze) to advice (silver) to binding checks (gold) in versioned
packs, one per stack, that follow the person across repos; the rope, frozen until its 30-batch review; the bill,
measured by the agents' own tools. Developers come first; data scientists, product owners and managers are a horizon
the design leaves open and nothing more. Linux, macOS and Windows stay targets, since the owner works on all three:
new code runs and is tested on the three, and the Windows minors left from the final review are fixed when a real
batch on Windows meets them. The install for six agents stays as it is, with no code for one more agent. Nothing is
reverted.
_Rejected:_ dropping Windows (the owner's work machine runs it); reverting the six-agent commits (work done, and
`cordee install` reuses their links for the packs' skills); fixing the Windows minors now (none has met a real batch
yet); building the rules after the 30-batch review (they do not depend on its verdict, and they are what the owner
uses every day); a feedback that becomes a rule at once (a one-off correction would harden into a rule).

## 137. Field test before rules, skipped-rope detector, baseline lint (2026-12-16)

An external review of the 5.0 roadmap found that the plan still built five rules tasks before the rope had seen a real
product batch: Cordee's own repo is familiar in every zone, so most batches there land at L1 and teach little. It also
flagged the unmeasured silent-skip risk (an agent that never calls `cordee rope` leaves no trace, beyond decision 132),
concept creep before real notes exist, and the open question on function-level checks such as `C901`. The order in
`docs/cordee-5.md` (Version 3) changes to six steps: two small roped batches on Cordee (enums, `--numstat`); a
zero-token skipped-rope detector comparing `git log` to the local journal in `cordee rope review`; atlas leaving 4.x
(so 4.x hooks and `AGENTS.md` stop quizzing twice); ten real roped batches on atlas with no new Cordee code (using a
plain step-back prompt if feature ordering gets in the way); a minimal rules system (plain notes without `--insist`,
`--against` or pack routing, one pack, `cordee lint` using a baseline on the `HEAD` version of touched files so
function-level rules like `C901` work without special cases, and consolidation kept as a prompt once real notes exist);
then the 30-batch review (pairing open notes per 10 batches with recurring corrections and the `retry-batch` rate).
Multiple packs, routing, `--insist`, `--against`, rule demotion and 90-day expiry wait until after the 30-batch review.
_Rejected:_ building the full multi-pack rules system before testing the rope on atlas (builds ahead of evidence and
adds concepts before real notes exist); keeping `cordee lint` strictly hunk-line based with a special case for `def`
lines (a baseline on touched files from `HEAD` handles every function-level rule and every tool uniformly); relying on
decision 132 alone for skip detection (misses sessions where `cordee rope` never ran); writing Cordee code to order
features (a step-back prompt stored as a pack skill needs no code).

## 138. The quiz tells the flow first, in the human's language, in the repo (2026-12-16)

The first real use of the rope went badly for the owner: the quiz was in English while they talk to the agent in
French, it asked before it explained anything, `quiz.md` was hard to find under `~/.cordee`, and `cordee rope answer`
printed Mermaid as raw text. Thirty batches with such a quiz would measure annoyance, not comprehension, so the owner
lifted for this one batch the freeze of decision 136 and the rule that nothing is written in the repo.

- Language: the agent tells the reviewer the language the human writes in, as in decision 43, and the reviewer writes
  everything in it, the "I don't know" box and the two lines the brief gives in English included. The harness knows
  that box by its missing letter, so it holds no word of any language. The terminal's messages stay in English.
- Flow first: the quiz opens with the intent, which the harness copies, then what was done and the diagram. Both leave
  the card, which keeps what was held back, the decisions taken alone and the gap with the intent, until grading.
- Place: `QUIZ.md` at the repo's root while it waits, excluded through the clone's `.git/info/exclude`. The key now
  tells that a quiz waits, so a deleted `QUIZ.md` still has to be skipped. A `QUIZ.md` that was there before is left
  alone and `seal` stops. Where the agent cannot write in `.git` (Codex), `seal` asks the human to add the line.
- Terminal: a diagram is replaced by the path of the file that shows it.

`See` now takes places of the repo only, the intent being in the quiz itself, and its links start at the root.
_Rejected:_ a line in `.gitignore` (a tracked file of the team's repo changes for one person's tool); a language
setting, or the fixed words translated in the code (decision 43); an English progress line in a French quiz (the
reviewer may miscopy a figure, but no decision rests on it); the whole card before the questions (it gives the answers
away); a check by the harness that the opening gives no answer away (it takes a reader, so it is the reviewer's job).

## 139. Measure reads git's own counts, blank lines included (2026-12-17)

`diff.measure` parsed the unified diff line by line with state flags to count non-blank changed lines and spot binary
files. It now reads counts and binary files from `git diff --numstat -z --no-renames` (plus `--no-index` against
`/dev/null` for untracked files), and reads hunks and deleted files from the patch split per file on `^diff --git `.
Line counts are now git's, blank lines included, which supersedes decision 67: the micro edit (5 lines) and the net
(400 code lines) now count blank lines too.
_Rejected:_ keeping blank lines out of the count (it brings the hand line-by-line parser back for a threshold that is
only a net).

## 140. The quiz happens in the conversation (2026-12-17)

Replaces decision 138, and with it what only served `QUIZ.md`: decisions 126, 128, 129, 133 and 134, and the saved
intent of 125. After one answer in `QUIZ.md`, the owner asked for fewer commands and a quiz in the chat: the file and
`cordee rope check` broke the flow, and a dive on a regular expression taught nothing. Decision 139's batch tried it
by hand: a short brief, two open questions, the answers in the owner's words, the grading by the agent. The owner
found it conclusive: it made them read code they had not read.

- The agent that wrote the batch asks and grades. There is no reviewer, no multiple choice, no key and no card.
- The human types no command. The agent runs the four left: `cordee rope [zones]`, `measure`, `record` and `review`.
  `record` takes one outcome per question, the tags and the human's words. Tags alone go to the last recorded batch:
  the human reads the grade after they answered, so they can only contest it later.
- `measure` still draws the hunk, so the agent cannot choose where the dive lands. The question is on the block that
  holds it.
- The agent commits locally once the human answered and nothing is left to redo. It never pushes.
- A measured batch no longer stops the next one: with no file to answer, a stop would need a command to lift it. Left
  uncommitted, it is measured again with what follows; committed without its result, it is a skip (decision 132).
- Journals written before this decision read as they are.

The price: the agent grades questions on its own code, so it can be lenient or hint at the answer. The skill asks it to
quote the code, and the rope stays a brake, not a lock.
_Rejected:_ keeping both ways to answer (two flows to maintain, and the trial settled it); a fresh reviewer that writes
the questions for the conversation (about 50,000 tokens per batch, for questions the author writes with more context);
multiple choice in the chat (the author would show its own right answer among two wrong ones, and an open answer shows
more); keeping `skip` (committing already says it).

## 141. Explain visually first, adapt scaffolding to tension, never trap on lone decisions (2026-12-17)

The first batch under decision 140 (`c2ad269`) showed that hiding the agent's lone decisions from the brief turned the
high question into a trap, pointing at line ranges without showing the block or its caller forced cross-file hunting
(split-attention), and packing two questions into one made the quiz feel like an exam rather than comprehension support.

- The brief now comes before the questions with the agent's lone decisions stated upfront and a visual adapted to the
  host interface (Mermaid or SVG/artifact in web/desktop/IDE, compact ASCII or Before/After table in a terminal).
- Scaffolding adapts to tension (faded scaffolding / expertise reversal): when `measure` sees a `taut` or unfamiliar
  zone, it prints a `Mode: guided` cue right before the quiz so the agent gives a visual, 2-3 named steps, a concrete
  input->output trace and accessible prediction questions; `normal` gets a compact visual; `slack` stays brief.
- Each question asks one single idea. For a dive, the agent shows or summarizes the drawn block and its caller right in
  the conversation. If a wrong answer exposes a mismatch on a lone decision, the agent confirms before committing.

_Rejected:_ per-agent UI detection via environment variables such as `CLAUDE_CODE_ENTRYPOINT` (fragile and against
decision 136: the agent already knows what its interface renders); keeping lone decisions hidden until grading (traps
the human instead of checking alignment); heavy diagrams in `slack` zones (expertise reversal slows familiar work).

## 142. The review lists the commits made without the rope (2026-12-17)

Decision 132 sees a batch measured, then committed without its quiz. It misses an agent that never ran `cordee rope`:
the 30-batch review would then count only the batches where the rope worked. `cordee rope review` now compares
`git log` with the journal, with no token.

- A recorded or skipped batch keeps in the journal the commit it was measured on, in the words column, unused on those
  lines. A commit whose parent is none of them is unroped. Amending keeps the parent, so it changes nothing.
- It looks at the human's own commits on the current branch, since the first of the last 30 batches. Merges and commits
  that are docs, locks, whitespace or renames only are left out.
- Batches journaled before this decision have no commit and are not used: until a new one is recorded, the line says
  `none`.
- It prints the share and up to five subjects, for the human to judge. Git cannot tell a commit written by hand from an
  agent's, and a micro edit at L0, a batch split in two commits or a rebase are listed too.

_Rejected:_ starting old journals at their first date (every batch already roped would be listed as unroped); matching
on the batch id (it is the hash of the working tree's diff, which an amend or one more line changes); a git hook that
records each commit (a global `core.hooksPath` masks it); a trailer in the message (nothing is written in the repo).

## 143. Questions on situations of use, and a lesson on "I don't know" (2026-12-17)

The quiz of decision 142's batch was tagged `unclear-question`. The high question asked why the journal keeps one
commit and not another, which is the agent's reason for an implementation detail. The dive was drawn on an argument
passed to `git diff`, so it tested git. An earlier dive had landed on a regular expression in the same way, and
forbidding syntax in the skill did not prevent the second one: it takes a rule on what to ask.

- Each question is a situation of use, and the answer is what the module does there, and why. Two tests drop the bad
  ones: knowing git or the language is enough to answer, or a wrong answer would not lead to misusing the module.
- When the drawn block is plumbing, the agent climbs to the first caller that decides something, and says so.
- On "I don't know" or a miss, the agent offers a lesson, then checks with a new question. Right there, the batch is
  recorded `right`: the rope wants the human to follow at the commit, not to have known before.

The price: climbing gives the agent some room to steer the dive, and the journal no longer tells an answer found alone
from one found after a lesson.
_Rejected:_ a longer list of forbidden questions (the list did not hold); weighing the draw by the kind of line (code
that guesses what plumbing is, for a choice the agent makes better); an outcome of its own for a lesson (one more word
in the journal, and no decision rests on it yet).

## 144. A batch can be bypassed when the human has no time (2026-12-17)

Until now a human in a hurry could only commit without answering: a skip, which puts the zone's next batch at L2 and
counts against `Answered`. That is a penalty for a busy day. `cordee rope bypass` lets the measured batch through when
the human says they have no time. Cordee is paused for that batch and concludes nothing about what they know.

- The agent commits locally right after, as it does after an answer. A human who commits without a word is still a skip.
- A bypass is neutral both ways: the dive an earlier skip left due stays due, or bypassing would be a way to erase it.
- At 3, 5, 8, 13... bypasses in a row in the repo, the agent offers to uninstall Cordee. A human who wants to keep it
  is asked less and less often. An answered or skipped batch starts the count again.
- `review` counts bypasses on a line of their own, out of `Answered`. They are among the last 30 batches, and their
  commits are not listed as unroped.
- `measure` prints the command, so the skill does not change.

The price: nothing proves the human really said it, as for the answers.

_Rejected:_ a pause of several batches or days (a state to keep and to forget about); offering to uninstall at every
bypass past the third (it nags someone who said no); guessing a lack of time from a missing answer (it would hide the
skips).

## 145. A few words answer a question, multiple choice when it is too subtle (2026-12-17)

On decision 144's batch, the high question was "what do you expect from Cordee on Thursday, and why?". The owner got
the tension right and was first graded wrong for the dive still due, which the question did not name. They had to guess
every aspect to cover, on an edge case: an exam, not a check that they follow.

- A question names the one aspect it asks about, on a common situation, and a few words answer it. This drops the "and
  why" of decision 143.
- What the question did not name is never a miss. The agent tells it, and it does not count.
- When the subject is too subtle for a few words, the agent asks it as multiple choice: three options a careful reader
  could believe. The agent picks the form, by the situation and the impact. This reverses decision 140 on that point.
- Both rules hold for the dive as for the high question.

The price: a multiple choice can be answered right by luck, one time in three, and the agent that wrote the code also
writes the options, so the right one may show. That is why it stays the second choice.
_Rejected:_ closed yes or no questions only (luck is one in two, and they say little of what the human has in mind);
multiple choice every time (picking an answer is easier than building one, and the owner found on decision 141's batch
that free text shows what is really in mind); a word in the journal for the form used (no decision rests on it yet).

## 146. Leave one repo with undeploy, the machine with uninstall (2026-12-17)

Decision 144 offers to uninstall Cordee after several bypasses in a row, and nothing did it. The bypasses are counted
per repo, and a human tired of the rope in one repo may want it in the others. Two pairs of commands, on the owner's
call:

- `cordee deploy [repo]` and `cordee undeploy [repo]`: the repo is the one given, else the current one. A repo is on
  until undeployed. Its shared git folder goes in `~/.cordee/off.txt`, so its worktrees follow, the ones made later
  included, and deleting its journal does not bring it back. Each `cordee rope` command there answers with one line.
  A batch measured before leaving is forgotten, or it would count as a skip on return. The bypass offer names
  `cordee undeploy`.
- `cordee install` and `cordee uninstall`: the command and the skill links. Run from a repo, `install` deploys it too:
  the human who installs there expects the rope there. `uninstall` removes from
  every skill folder what links to this clone, even for an agent removed since, and leaves the rest. It keeps
  `~/.cordee`; `--purge` deletes it after a `y` typed by the human, so an agent running it alone gets a no.
- On Windows, each line of `cordee.cmd` that runs Python ends with `& exit /b`: cmd reads a batch file line by line,
  and `uninstall` deletes the file under it.

The price: the agent still loads the skill and runs one command per batch in an undeployed repo; a repo moved
elsewhere is on again; commits made meanwhile show as unroped in the review after a return; a link to an older clone
is left for the human to remove.

_Rejected:_ a repo off until deployed (one more step in each new repo, for a first use that already works); picking
repos with the space bar out of a repo (`undeploy` takes a path, which does it with no terminal code on three systems);
uninstall acting on the current repo (the human expects it to leave the machine); a marker in the repo (nothing is
written there) or in the workspace (each worktree has its own, and deleting the journal would lose it); `--purge`
without a question (the notes are not rebuilt from git).

## 147. Aim at a fleet that merges alone, and grade an intent gap as the code's (2026-12-18)

After decision 146's quiz, the owner set the target 5.0 heads for: several agents code, push and merge pull requests
on main while the human does something else. Two needs follow. Comprehension of what ships climbs away from the code
as the fleet grows: a block, then a module, a feature, the product. And trust rests on what checks the work before it
ships, so that an agent can be let to merge.

The rope as it stands clashes with that on three points: a quiz blocks each batch, so the human is the fleet's
bottleneck; the unit is a local batch, where a fleet delivers pull requests; the dive goes down to code blocks, where a
human who reads ten pull requests a day stays at the feature. It holds on three: questions on situations of use
(decision 143), tension per zone, and corrections that ripen from bronze to gold (`docs/cordee-5.md` section 4).

The path, agreed with the owner. None of it is built before the 30-batch review:
- a. Before coding, the agent states the situations of use of the change, each with its expected outcome, and the
  human validates them. They become tests, and the quiz checks the human against what they validated.
- b. The unit moves from the batch to the pull request. The quiz comes at merge time, without blocking the agent, on a
  sample drawn by tension.
- c. Tension per zone becomes a level of merge autonomy. Taut: the human merges. Normal: an agent merges on green
  checks and the go of an independent reviewer agent, and the human reads a digest. Slack: auto-merge, with a sampled
  audit. A zone loses a level on a revert, a `retry-batch` or a bug found after merge.
- d. Trust rests on checkers: the repo's tests, the gold rules of the packs, an independent reviewer. Look at Claude
  Approvals before building any of it (`docs/cordee-5.md` section 3).
- e. Measured per zone: the `retry-batch` rate, reverts after merge, intent gaps found.

During the ten atlas batches, (a) is tried by hand: the agent lists the situations before coding, and the human says
whether they are the right ones.

One change now, in the grading. On decision 146's batch, the owner's answer gave what they meant and the code did
otherwise; it was graded as a miss. The agent now tells "the human did not understand" from "the code differs from
what the human meant". An answer that gives the intended behavior is right. The gap is the code's, named as such, and
the batch is redone (`retry-batch`) or the human keeps the code as it is.

The price: the 30-batch review judges a rope already known to be a step, not the end; until then the rope still
blocks each batch.

_Rejected:_ dropping the quiz once agents merge (comprehension would stop instead of climbing); building (a) to (e)
now (the rope has six real batches, its review comes first); grading an intent gap as a miss (it charges the human
with the agent's error, and teaches them to answer what the code does instead of what they want).

## 148. Stop the rope as the owner's daily flow, agents-kit takes over (2026-12-19)

`cordee rope review` on this repo, after ten batches: 9 answered, 1 skip, 2 caught by `retry-batch`, 2 unclear
questions out of 18, a median quiz time of 16 min 45 s with 4 batches over 30 min left out. The quiz catches real
errors, but at that price per batch it keeps the human as the bottleneck decision 147 wants to remove. The owner stops
the rope as their daily flow before its 30-batch review, and moves to their agents-kit. `v5-alpha` stays a branch,
unmerged. 4.x stays on `v4` for the pilots.

What the ten batches taught, and goes on in agents-kit:
- Ask about situations of use, one aspect at a time, answered in a few words (decisions 143 and 145). `intent` states
  them before coding, as decision 147 (a) planned.
- Show the visual first and state the agent's lone decisions upfront (decision 141). `pr-brief` does it at the pull
  request.
- An intent gap is the code's fault, not the human's miss (decision 147).
- Trust rests on checks the agent runs itself (decision 147, d). `checks` sets them up in a repo, and `taste-core`
  runs ruff and ast-grep on the lines a change adds, with a baseline: the `cordee lint` of `docs/cordee-5.md` section
  4.4, never built here.

Not carried over: the quiz, the journal and its review, the bill. Tension per zone stays an idea for merge autonomy
(decision 147, c), to try once several agents merge.

The price: nothing checks any longer that the human followed a change; they read the card, nobody asks. The rope's
figures stop at ten batches on one repo, by its author.

_Rejected:_ finishing 5.0 up to its 30-batch review (weeks of batches on a flow the owner already left); a sampled
quiz at merge in agents-kit now (decision 147, b, waits for cards and a fleet); deleting `v5-alpha` (its code and
decisions are a source to port from, as `v4` is).
