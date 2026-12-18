# The rope: Cordee 5.0's comprehension loop

Version 12, 2026-12-18 (decision 147: an intent gap is the code's, not a miss).
Replaces the comprehension part of `cordee-v2-architecture-spec.md` (`/debrief`, optional prediction question).
Versions 1 and 2 were in French (`la-corde.md`).

## 1. Intent

The human stays roped to the agent: they understand what the agent does at a high level, and can dive into any
detail. When they no longer follow, the agent slows down. The rope makes the developer practice this at every batch,
so they stay relevant. It checks no one: nothing about the person leaves the machine.

Success:
- a quiz takes under two minutes;
- the agent slows down only when the human really lost track;
- the human never wants to cut the rope.

## 2. The loop

The agent runs every command; the human only talks.

1. Before the batch, the agent runs `cordee rope [zone...]` with the zones it expects to touch. It prints the budget
   (section 8) and the zones in `taut`. Then the agent states the intent (section 5).
2. Light clarification: the agent asks questions only on a structural or irreversible ambiguity, two or three at
   most, each with a default ("without an answer, I go with X"), so a plain "go" is enough. In a `taut` zone, these
   questions sit inside the two-or-three-line announcement (section 8).
3. During the batch, the project's deterministic checks run in the agent's loop. The rope stays out of it.
4. At the end of the batch, before any commit, `cordee rope measure` computes the level with no token (section 4).
   At L0 nothing happens: the agent goes on, or commits locally if the repo's git habits say so. At L1 or L2 it
   prints how many questions to ask and the places drawn for the dives.
5. The agent writes a short brief and the questions in the conversation (sections 5 to 7), then stops.
6. The human answers in a few words, with any remark in the same reply. The agent grades against the code, tells
   what it decided alone, and redoes what the human wants redone.
7. The agent runs `cordee rope record` with each outcome, the tags (section 7) and the human's words, then commits
   locally once nothing is left to redo, without asking again. It never pushes. The result sets the zone's tension
   for the next batches (section 8).

`measure` refuses the next batch while the recorded one's files still differ from the HEAD it was measured on, so a
batch is not quizzed again with the next one; after a `retry-batch` it measures them again, if the human asks.

When the human says they have no time, the agent runs `cordee rope bypass` instead of `record`, then commits locally.
The pause lasts that one batch and costs nothing (section 8).

The harness never blocks a commit and installs no git hook. The brake is soft and acts on the next batch. If the human
commits without a word, the batch counts as skipped (section 8). A batch neither answered nor
committed is measured again with what comes next, since both are in the working tree. An agent that ignores
`cordee rope` is not stopped: a hard block would bring back the commit gate, and the urge to get around it. The quiz
comes at the batch, not at the push, so the rope brakes early enough.

## 3. Guardrails

- No per-module contract files, no orchestrator, no sub-agent: the high question rests on the intent and the real
  diff.
- The rope brakes on scope and familiarity, not on a line count (section 8).
- Total silence at L0.
- The human can report an agent defect in the same reply as their answers, to feed future checks.
- Soft brake, no git hook.
- The quiz happens before the commit, in the conversation. The human types no command.
- The human never answers before they were explained the batch (with a visual suited to the interface) and the agent's
  lone decisions: the quiz checks alignment, never a hidden trap.
- The human answers, never the agent. The agent grades against the code and quotes it.
- One high question and one dive at most, plus one only when an over-budget batch was kept as is.
- An error caused by the agent never tightens the rope.
- Chance (whether a dive comes, and where) is drawn by the harness, never by a model.
- No streak, no badge: nothing that rewards answering at random.

## 4. Levels

Computed from the diff and the local journal, with no token.

L0, silence, when none of the files is on the sensitive list and the batch is one of:
- docs only (`*.md`, `*.rst`, `*.txt`, `docs/`), lock files or generated files;
- whitespace only (`git diff -w --ignore-blank-lines` is empty);
- renames only (100% similarity);
- a micro edit: at most 5 lines in one file, in a familiar zone at `slack` (threshold to recalibrate).

At L0: no question, no output line, nothing in the journal. Agent instruction files (`AGENTS.md`,
`CLAUDE.md`, `GEMINI.md`, Copilot's, Cursor's and Antigravity's instructions and rules, skills), CI and IDE settings
are sensitive by default, so never L0.

L1: the high question alone. The default.

L2: the high question and a dive, when any of:
- a sensitive code file is touched;
- a touched zone is unfamiliar;
- a touched zone is `taut`;
- the batch went over budget and the human kept it (then one more question is allowed, still under two minutes);
- the dive draw picks this batch (section 6).

## 5. The high question

Input: the intent, the diff and the computed zone list. No contract.

The intent costs the human nothing:
- when their request stands on its own, it is the intent;
- when the batch follows an exchange ("ok, do option B"), the agent distills one or two lines of intent, in the human's
  language, and shows them before coding. The human can correct them.

It stays in the conversation and is written nowhere.

What it tests: the model the human holds at the level of their intent, against what the diff really does. The agent
asks one single idea (never a double question), answerable from the explained flow without hunting across files:
- consequence: "With this batch, what happens to <one named thing> when <situation from the intent>?"
- reach: "Which command, besides <the intent's target>, now behaves differently?"
- trade-off: "In <situation>, which one does the module keep, <A> or <B>?"

Every question, high or dive, follows these rules:
- It puts the human in a situation of use, a common one rather than an edge case. The answer is what the module does
  there.
- It names the one aspect it asks about, and a few words answer it, without reading code line by line. The answer can
  be richer than yes or no, never an essay.
- When the subject is too subtle for that, the agent asks it as multiple choice: three options a careful reader could
  believe, with no hint at the right one. The agent chooses between the two forms, by the situation and the impact.
- "I don't know" is an answer (section 7), in both forms.

The agent drops a question when:
- someone who knows git and the language, but not this module, could answer it;
- a wrong answer would not make the human misuse the module or break it later. The agent's reasons for an
  implementation detail fall here.

## 6. The dive

The harness draws one hunk of code, sensitive files included: never one of tests, docs or lock files while the
batch holds code. A deleted file has no line left to cite, so it gives no hunk; a hunk that only deletes, in a
file that stays, is cited at the line next to the gap. Starting weights, to recalibrate:
- 3 for a sensitive file;
- 2 in an unfamiliar zone;
- 2 in a `taut` zone;
- 1 elsewhere.

To avoid split-attention, the agent pastes or summarizes the drawn block and its caller directly in the conversation
(with its path and lines), then asks one single question on it, under the rule of section 5: a concrete input->output
prediction in guided mode, or its role, what it protects or a side effect otherwise. When the block is plumbing (an
argument passed on, a regular expression), the agent climbs to the first caller that decides something, says so, and
asks there. Chance still picks the place; the agent only climbs from it.

Why chance: the human does not know where the dive lands, so they keep the ability to go down anywhere, and the agent
cannot steer the dive away from its weak spot. The draw, whether a dive comes and where, is seeded with the batch id
and a salt drawn once per workspace: measuring the same batch again gives the same draw.

The dive rate, per zone, applies to batches above L0:
- 20% to start;
- doubled after a missed dive in the zone;
- back to 20% after three right dives in a row.

## 7. The brief, the grading and tags

The agent explains the batch first, adapts its scaffolding to tension, and states any decisions it took alone upfront
so the quiz checks comprehension rather than setting traps:
- `Mode: guided` (`taut` or unfamiliar zone, signaled by `measure`): a visual suited to the host interface (Mermaid, or
  SVG/artifact when supported and helpful, in web/desktop/IDE; compact ASCII or a Before/After table in a terminal),
  2-3 named steps, one concrete input->output trace, and accessible questions.
- `normal`: a short brief with a compact visual (flow or Before/After table).
- `slack`: a brief of 2 lines, visual only if helpful, avoiding expertise reversal on familiar code.

Then come the zone's state as `measure` prints it, the questions, and an invitation to add remarks.

The grading comes after the answers. For each one, the agent quotes the lines that settle it and names what the answer
missed, without flattery. An answer is right when the aspect asked is there, even if a detail is missing. What the
question did not name is never a miss: the agent tells it, and it does not count. Then comes any gap with the intent
(or "none"). An answer that gives what the human meant, where the code does otherwise, is right: the gap is the
code's, and the batch is redone (`retry-batch`) or the human keeps the code as it is. If a wrong answer exposes a
mismatch on a decision the agent took alone, the agent confirms with the human before committing.

On "I don't know" or a miss, the agent offers a lesson, and does not insist. On a yes it teaches: plain words, one
concrete example, one step at a time. It asks whether it is clear, then checks with a new question on another situation.
A right answer there is recorded `right`: the batch is understood. Without a lesson, the first answer is recorded.

The human adds their remarks in their own words, with the answers or after the grading. The agent puts a
tag only when those words call for it, and tells which one:
- `retry-batch`: the agent did it wrong, or not what was wanted. The batch is redone with the human's note. The
  answer does not count against the rope, since the gap was the agent's. It counts as a catch for the 30-batch review.
- `tune-harness`: the harness should have prevented it. The journal keeps the human's words, and `record` prints the
  earlier ones of the same zones. On the second occurrence of the same kind, the agent proposes the cheapest durable
  form, in this order:
  1. a refactor of code, a type or an API that makes the error impossible by construction;
  2. a test;
  3. a linter rule (ast-grep or the project's linter);
  4. a line of `AGENTS.md`, as a last resort.

  It makes it only on a yes, in a batch of its own. It is an ordinary change of the project, which runs in CI without
  Cordee. Subtraction rule: in the same batch, the agent looks for the line of `AGENTS.md` or of a skill that the
  change makes useless, and proposes to delete it.
- `unclear-question`: the question was badly put, or the human contests its grade. It does not count against the rope.

`cordee rope record` takes one outcome per question, then the tags, then the words after `--`. Tags alone go to the
last recorded batch, so a remark that comes after the grading, or after the commit, is not lost.

## 8. Tension and brake

Tension belongs to a person and a zone. It is computed from the local journal and stored nowhere else. Three steps:
`slack`, `normal`, `taut`.
- A zone starts `normal`; `taut` where the person never committed (familiarity read from `git log`, no token). A zone
  that started `taut` stays `taut` until three right high answers in a row, even after the person's first commit there.
- A wrong high answer or "I don't know", not made up for by a lesson (section 7) and without `retry-batch` or
  `unclear-question`, makes the zone `taut`.
- Three right high answers in a row in the zone loosen it one step.
- A batch measured above L0, then committed without a recorded result, counts as skipped at the next `measure`. A
  skip puts the zone's next batch at L2, tension unchanged.
- A bypassed batch changes nothing: no tension, no dive due, and the dive an earlier skip left due stays due. It says
  the human had no time, not what they know. At 3, 5, 8, 13... bypasses in a row in the repo, `bypass` tells the agent
  to offer to take Cordee off this repo (`cordee undeploy`): a rope always bypassed is of no use. An answered or
  skipped batch starts the count again.
- In a repo Cordee left (`cordee undeploy`), every `cordee rope` command says so in one line and does nothing else,
  worktrees included. `cordee deploy`, or `cordee install` run from the repo, turns it back on, with its journal as
  it was.
- Across several zones, the strictest tension sets the budget.

### What the research says about `batch-lines`

- Lines: in the Cisco study published by SmartBear, defect density found drops past about 200 lines per review. Old,
  pre-AI industrial data, published by a review-tool vendor. No threshold is validated for agent-written diffs.
  ([agileconnection](https://agileconnection.com/article/largest-case-study-code-reviews-ever))
- Files: at Microsoft, review comments are less often useful past about 20 files.
  ([Microsoft Research](https://microsoft.com/en-us/research/wp-content/uploads/2015/05/PID3556473.pdf))
- Spread: in just-in-time defect prediction (Kamei et al., 2013), diffusion metrics (subsystems, directories, files,
  entropy) measure how scattered a change is; the more scattered, the more defects, since the developer must keep more
  places in mind. Read in papers that reuse it, not in the original.
  ([arXiv 2109.13634](https://arxiv.org/pdf/2109.13634))
- Tangled changes: up to 29% of changes mix several concerns (Tao and Kim, 2015); splitting them helps reviewers, and
  a controlled experiment reports fewer false positives.
  ([Tao and Kim](https://hunkim.cse.ust.hk/papers/tao-msr2015.pdf); [PeerJ](https://peerj.com/articles/cs-193))
- Reviewability: description, size and a coherent history matter (Ram et al., 2018).
  ([preprint](https://zenodo.org/records/1323659/files/preprint.pdf))

Size matters, but as a proxy. What makes a batch hard to understand is the number of places to hold in mind, the
number of concerns mixed and unfamiliarity. Counting lines also penalizes tests, and an agent writes more lines than a
human for the same scope.

### The budget of a batch

Starting values, to recalibrate over the 30 batches:

| Tension  | Zones touched | Unfamiliar zones besides the target |
|----------|---------------|-------------------------------------|
| `slack`  | 4 at most     | 1                                   |
| `normal` | 2 at most     | 1                                   |
| `taut`   | 1             | 0                                   |

- A zone is the path two levels from the root (`src/billing`), depth configurable.
- A batch's zones are those of its code. Tests, docs and locks never make a zone familiar, so a zone that holds
  only them would always start `taut`: it does not count, unless the batch holds no code at all. A sensitive file
  counts as code, Markdown or not: its zone counts and its hunks can be drawn for a dive.
- Mixed concerns are not measured in phase 1: a co-change heuristic gives too many false positives (new files, central
  routers). The agent keeps the rule of one concern per intent.
- Lines are only a net: past about 400 lines of code (tests excluded), the agent proposes a split, at any tension.

Where the brake acts:
- Before the batch, `cordee rope` gives the budget for the zones passed, and the agent plans within it. Each path
  passed counts as the zone measure would give it, a file as its folder's, and a zone of tests or docs alone
  does not count, as at measure. A word that is not a path in the repo is refused, so a typo of a command is no
  brake; a folder still to create is written with a slash (`src/export/`).
- In `taut`, the agent first writes in two or three lines what it will touch and why, with its clarification
  questions if any, then waits for a go. That is the brake the human sees.
- After the batch, if the measure goes over budget, the agent proposes a split before handing off. If the human keeps
  the batch, it goes to L2, with one more question allowed.

## 9. State and files

Nothing is written in the repo: no quiz file, no trailer, no CI job. Everything lives under
`~/.cordee/workspaces/<slug>/`:
- `pending.json`: the measured batch, until its result is recorded or it is bypassed.
- `last.json`: the last recorded or bypassed batch.
- `journal.tsv`, append-only: time, zones, level, question form, result (right, wrong, don't know, skipped, bypassed),
  tags, the human's words, and for a recorded, skipped or bypassed batch the commit it was measured on.
- `times.tsv`: when each batch was measured and recorded.
- `config.yml`, optional: extra sensitive entries, zone depth, doc patterns.
- `salt`: drawn once, it seeds the dive draw with the batch id (section 6).

The messages of `cordee` are in English, as git's own; the agent writes to the human in their language. `measure`
gives one factual line computed from the journal, for example:

```
Zone src/billing: normal [##-] (2/3 before slack, budget 4 zones) | Repo: 5/8 zones at slack
```

When any touched zone is `taut` or unfamiliar, `measure` also prints a `Mode: guided` line right before the agent
writes the quiz, so the script leads the posture rather than relying on the agent's memory of the skill.

`record` ends with the facts that changed: a zone that moved to another step, or the agent errors caught this month. No
streak, no badge.

For the agent, a global skill of about thirty lines describes the loop. The same agent codes, asks and grades: it
costs no sub-agent, and it has the context.

No git hook: a global `core.hooksPath` masks every repo's `.git/hooks/`, and `pre-commit install` refuses to run
while it is set.

Optional team mode: the same files, plus one line in `AGENTS.md`.

## 10. What comes from v4

- `journal.py`: the local journal, plus tags and tension.
- `size.py`: diff measurement, now giving zones, files and code lines without tests.
- `brief.newcomer`: familiarity by author, on a path prefix instead of a contract's paths.
- `contracts.SENSITIVE`: the kit's list, keeping agent instruction files, CI and IDE settings, dropping `cordee/`.

Dropped: the multiple choice quiz in a file with its key, contracts, drift, `map` and `contract` levels, trailers, the
commit gate, the ledger, the cockpit, CI replay.

## 11. Approaches considered

What triggers the brake:
- A. A line count, as v4's `batch-lines`. Simple, but it measures volume and penalizes tests: kept only as a net.
- B. A scope budget (zones touched, unfamiliar zones), no token. Chosen. Mixed concerns measured by co-change are left
  out of phase 1 for their false positives.
- C. Difficulty judged by an LLM. Rejected: tokens, not reproducible, and the judged agent can sway it.

Where the brake acts:
- A. A commit gate, as in v4. Rejected: it blocks the human for the agent's fault and pushes to cut the rope.
- B. The next batch. Chosen.

When the quiz comes:
- A. At the push. Rejected: the rope would brake too late.
- B. At the end of the batch, before the commit. Chosen.

Where the high question comes from:
- A. Module contracts. Rejected by guardrail.
- B. The intent and the diff. Chosen.

Where the quiz is answered:
- A. In the conversation, graded by the agent. Chosen after a trial on a real batch (decision 140).
- B. In `QUIZ.md`, multiple choice, in the editor or at the terminal. Tried first, then dropped: the file and its
  commands broke the flow, and a fresh reviewer cost about 50,000 tokens per batch.

What form the questions take:
- A. Open ("what do you expect from the tool here, and why?"). Tried, then dropped: the human had to guess every aspect
  the agent would grade (decision 145).
- B. One named aspect, answered in a few words, with multiple choice when the subject is too subtle. Chosen.
- C. Multiple choice every time. Rejected: the human picks an answer instead of building one.

## 12. What the rope does not do

Out of scope: a UI, voice, JSON output (it comes with a UI), team metrics, trailers, a CI dependency, contracts, an
orchestrator, streaks or badges.

Failures, even if it all works:
- the human cuts the rope;
- answers turn into a ritual, given without reading;
- the agent grades to please, or hints at the answer;
- the rope tightens for the agent's errors;
- anything about the person leaves the machine.

## 13. The 30-batch review

- The harness's share of tokens stays at 12% or less.
- At least 3 real errors were caught (`retry-batch`) that the checks had missed.
- The human answers at least one time in two (skips count against, bypasses are counted apart).
- `cordee rope review` also lists the unroped commits: those of the human, since the first of the 30 batches, whose
  parent is not a commit a batch was measured on. They show an agent that never ran `cordee rope`. Merges and commits
  that are docs, locks, whitespace or renames only are left out. It is a list to judge, not a count of missed quizzes:
  a commit written by hand, a micro edit at L0, a batch split in two commits or a rebase end up there too.
- The median quiz takes under two minutes. It runs from `measure` to `record`, so it holds the agent's writing and
  grading too.
- Under 20% of questions are tagged `unclear-question`.
- Each move to `taut` was justified: at the end, the human judges whether the next dive found a real gap.
- Delayed recall: at the end, the human explains 3 zones drawn at random, from memory.

If the LLM part fails, keep what costs no token: levels, the scope budget and the checks born from `tune-harness`.

## 14. Left to the builder

The slug's form, default doc patterns, exact command names.

## 15. Settled on 2026-12-14, the quiz's place on 2026-12-17

- Soft brake; quiz at the batch, before the commit; hybrid intent at no cost.
- No global git hook; no co-change concerns in phase 1; the quiz in the conversation, graded by the agent, and no
  command for the human; refactor first among durable forms, with the subtraction rule; optional team mode.
- The agent commits locally once the human answered and nothing is left to redo or confirm. L0 may chain or commit
  locally. Never a push; 1 high question and 1 dive, one more only for a kept over-budget batch; a factual progress
  line, no streak; light clarification with defaults; visual before the questions, adapted to tension and interface.
- A zone started `taut` stays so until three right high answers in a row; the strictest tension sets the budget;
  `cordee rope` takes the expected zones; `measure` after `retry-batch` is the human's choice.
