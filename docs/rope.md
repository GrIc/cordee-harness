# The rope: Cordee 5.0's comprehension loop

Version 4, 2026-12-16 (decision 138: the quiz after its first real use). Replaces the comprehension part of
`cordee-v2-architecture-spec.md` (`/debrief`, optional prediction question). Versions 1 and 2 were in French
(`la-corde.md`).

## 1. Intent

The human stays roped to the agent: they understand what the agent does at a high level, and can dive into any
detail. When they no longer follow, the agent slows down. The rope makes the developer practice this at every batch,
so they stay relevant. It checks no one: nothing about the person leaves the machine.

Success:
- a quiz takes under two minutes;
- the agent slows down only when the human really lost track;
- the human never wants to cut the rope.

## 2. The loop

1. Before the batch, the agent runs `cordee rope [zone...]` with the zones it expects to touch. It prints the budget
   (section 8) and the zones in `taut`, then the `retry-batch` and `tune-harness` tags the human put on the last
   graded batch since the agent last ran it (section 7). If the previous batch's quiz waits for an answer, the agent
   stops and says so: that is the only reminder, carried by the global skill. Then the agent states the intent
   (section 5). Saving it is refused while a quiz waits, since grading clears the intent.
2. Light clarification: the agent asks questions only on a structural or irreversible ambiguity, two or three at
   most, each with a default ("without an answer, I go with X"), so a plain "go" is enough. In a `taut` zone, these
   questions sit inside the two-or-three-line announcement (section 8).
3. During the batch, the project's deterministic checks run in the agent's loop. The rope stays out of it.
4. At the end of the batch, before any commit, `cordee rope measure` computes the level with no token (section 4).
   At L0 nothing happens: the agent goes on, or commits locally if the repo's git habits say so, and never pushes.
   At L1 or L2, a fresh reviewer writes the opening, the questions and the card, in the language the human writes in.
   Then `QUIZ.md` opens (section 9).
5. The human reads what was done, then answers in `QUIZ.md`: multiple choice, always with an "I don't know" box.
6. Grading is offline and opens the card. The human may tag an agent defect (section 7). After a `retry-batch`, the
   agent fixes the working tree; running `measure` again is the human's choice, to spare a second loop on an obvious
   fix.
7. The human commits. The result sets the zone's tension for the next batches (section 8). Until then, `measure`
   refuses the next batch when the graded one's files still differ from the HEAD it was measured on, so a graded
   batch is not quizzed again with the next one; after a `retry-batch` it measures them again.

The harness never blocks a commit and installs no git hook. The brake is soft and acts on the next batch: the agent
waits for the answer, then adapts its budget. An agent that ignores `cordee rope` is not stopped: a hard block would
bring back the commit gate, and the urge to get around it. The quiz comes at the batch, not at the push, so the rope
brakes early enough.

## 3. Guardrails

- No per-module contract files, no heavy orchestrator: the high question rests on the intent and the real diff.
- The rope brakes on scope and familiarity, not on a line count (section 8).
- Total silence at L0.
- When the card opens, the human can tag an agent defect to feed future checks.
- Soft brake, no git hook.
- The quiz happens before the commit, in `QUIZ.md`, never in the agent's chat.
- The human never answers before they were told the flow, and the flow never gives an answer away.
- One high question and one dive at most, plus one only when an over-budget batch was kept as is.
- An error caused by the agent never tightens the rope.
- Chance (the right box, the dive's place) is drawn by the harness, never by a model.
- No streak, no badge: nothing that rewards answering at random.

## 4. Levels

Computed from the diff and the local journal, with no token.

L0, silence, when none of the files is on the sensitive list and the batch is one of:
- docs only (`*.md`, `*.rst`, `*.txt`, `docs/`), lock files or generated files;
- whitespace only (`git diff -w --ignore-blank-lines` is empty);
- renames only (100% similarity);
- a micro edit: at most 5 lines in one file, in a familiar zone at `slack` (threshold to recalibrate).

At L0: no question, no card, no output line, nothing in the journal. Agent instruction files (`AGENTS.md`,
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

Input: the intent, the diff and the computed zone list. No contract, no author conversation.

The intent costs the human nothing:
- when their request stands on its own, the agent copies it word for word;
- when the batch follows an exchange ("ok, do option B"), the agent distills one or two lines of intent, in the human's
  language, and shows them before coding. The human can correct them, and the fresh reviewer gets the context it would
  lack otherwise.

What it tests: the model the human holds at the level of their intent, against what the diff really does. The reviewer
picks one of three forms, where intent and diff drift apart most:
- consequence: "With this batch, what happens when <situation from the intent>?"
- reach: "What changes behavior outside <the intent's target>?"
- implicit decision: "Your intent said nothing about <X>. What did the agent choose?" Preferred when the agent
  decided alone.

Format:
- three boxes, then "I don't know" last;
- links to one to three places of the diff;
- a hint that says where to look, never which box;
- the right box's place is drawn by the harness, and the key is hashed, as in v4: a brake on a glance, not a lock.

It can be answered without reading code line by line. The diff stays open for whoever wants to check.

## 6. The dive

The harness draws one hunk of code, sensitive files included: never one of tests, docs or lock files while the
batch holds code. A deleted file has no line left to cite, so it gives no hunk; a hunk that only deletes, in a
file that stays, is cited at the line next to the gap. Starting weights, to recalibrate:
- 3 for a sensitive file;
- 2 in an unfamiliar zone;
- 2 in a `taut` zone;
- 1 elsewhere.

The reviewer writes a line-level question on that hunk: what this code returns for this input, or what breaks if this
line goes. Same format as the high question.

Why chance: the human does not know where the dive lands, so they keep the ability to go down anywhere, and the agent
cannot steer the dive away from its weak spot. The draw, whether a dive comes and where, is seeded with the batch id
and a salt drawn once per workspace: measuring the same batch again gives the same draw.

The dive rate, per zone, applies to batches above L0:
- 20% to start;
- doubled after a missed dive in the zone;
- back to 20% after three right dives in a row.

## 7. The opening, the card and tags

The reviewer explains the batch in two parts, split by what the human may know before they answer.

The opening comes before the questions, in `QUIZ.md`: the intent, copied by the harness, then what was done, step by
step, and a Mermaid diagram (sequence, flow or components, whichever shows the behavior best), left out only when the
change is too linear for a drawing to help. Nothing in it gives an answer away: the reviewer writes it after the
questions and reads it again against each one.

The card is stored apart in `~/.cordee/` and shown only after grading. It is read in a terminal, so it has no diagram,
and it does not repeat the opening. A heading appears only when it says something:
- What: what the opening held back because it would have given an answer away.
- Where: zones and files touched, computed by the harness, not written by the model.
- When: when this code runs, if that changed.
- Who: what calls it or is affected, if that changed.
- How: only when the approach does not read from the diff.

Two lines are always there: "Decisions the agent took alone" (or "none") and "Gap with the intent" (or "none").

After grading, the human sees each question right or wrong with its hint, then the card. They may add one or more
one-word tags:
- `retry-batch`: the agent did it wrong, or not what was wanted. The batch is redone with the human's note. The
  answer does not count against the rope, since the gap was the agent's. It counts as a catch for the 30-batch review.
- `tune-harness`: the harness should have prevented it. The journal keeps the diff location and the human's words.
  On the second occurrence of the same kind, the agent proposes the cheapest durable form, in this order:
  1. a refactor of code, a type or an API that makes the error impossible by construction;
  2. a test;
  3. a linter rule (ast-grep or the project's linter);
  4. a line of `AGENTS.md`, as a last resort.

  It makes it only on a yes, in a batch of its own. It is an ordinary change of the project, which runs in CI without
  Cordee. Subtraction rule: in the same batch, the agent looks for the line of `AGENTS.md` or of a skill that the
  change makes useless, and proposes to delete it.
- `unclear-question`: the question was badly put. It does not count against the rope and feeds the reviewer's
  instructions.

The human tags in their own terminal, which the agent does not read. So the next `cordee rope` prints the last
graded batch's `retry-batch` and `tune-harness` tags with the human's words, a `tune-harness` with the earlier ones
of its zones, each tag once. Nothing of the quiz, its answers or the card comes with them.

## 8. Tension and brake

Tension belongs to a person and a zone. It is computed from the local journal and stored nowhere else. Three steps:
`slack`, `normal`, `taut`.
- A zone starts `normal`; `taut` where the person never committed (familiarity read from `git log`, no token). A zone
  that started `taut` stays `taut` until three right high answers in a row, even after the person's first commit there.
- A wrong high answer or "I don't know", without `retry-batch` or `unclear-question`, makes the zone `taut`.
- Three right high answers in a row in the zone loosen it one step.
- Skipping the quiz (`cordee rope skip`) puts the zone's next batch at L2, tension unchanged. A batch measured above
  L0, then committed without its quiz, counts as skipped at the next `measure`.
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

`QUIZ.md`, at the repo's root, is the current quiz and the only place to answer. It is there only while the quiz
waits: grading moves it to `last-quiz.md`, a skip deletes it. `seal` keeps it out of git with one line in the clone's
`.git/info/exclude`, which its worktrees share, unless the repo ignores it already, so neither `measure` nor a commit
sees it. A `QUIZ.md` that is not the rope's is never overwritten. Nothing else is written in the repo: no trailer, no
CI job.

Everything else lives under `~/.cordee/workspaces/<slug>/`:
- `intent.md`: the current batch's intent. It lasts until the batch's quiz is graded or skipped, or its measure
  ends at L0; a measure above L0 without it asks for it.
- `key`: the hashed key of the quiz that waits.
- `last-quiz.md`: the last graded quiz, with the human's ticks.
- `card.md`: the card, hidden until grading, then kept as `last-card.md`.
- `journal.tsv`, append-only: time, zones, level, question form, result (right, wrong, don't know, skipped), tags,
  the human's words.
- `config.yml`, optional: extra sensitive entries, zone depth, doc patterns.
- `relayed`: the time of the last tag `cordee rope` printed for the agent, so it prints each once.
- `salt`: drawn once, it seeds the dive draw with the batch id (section 6).

The whole quiz is in the language the human writes in, "I don't know" included: the agent tells it to the reviewer.
The messages of `cordee` in the terminal stay in English, as git's own. The opening ends with two lines that
`measure` gives in English and the reviewer translates: how to answer, and before it one factual line computed from
the journal, for example:

```
Zone src/billing: normal [##-] (2/3 before slack, budget 4 zones) | Repo: 5/8 zones at slack
```

After grading, one factual line of state: a zone that moved to `slack`, or the agent errors caught this month. No
streak, no badge.

Two ways to answer `QUIZ.md`, never in the agent's chat (zero token, the author never sees the answers, and it stays
readable):
- IDE mode: once the reviewer has written the questions, `QUIZ.md` opens in the current editor (`code`, `idea` or
  `$EDITOR`), next to the diff. A `$VISUAL` or `$EDITOR` may need a terminal, which the agent's tool lacks: `seal`
  then also gives the command to open it in the human's own terminal, or `cordee rope answer`. The human ticks,
  saves, then `cordee rope check` grades. A question with no box ticked means the editor has not saved yet (VS Code
  does not save on its own, and "I don't know" is always there): `check` grades nothing, journals nothing, keeps the
  quiz and asks the human to save it and run `check` again.
- Terminal mode: `cordee rope answer` prints the opening, with the path of `QUIZ.md` in place of the diagram, which a
  terminal would show as code. It reads one answer per question on standard input (1, 2, 3 or 4), updates `QUIZ.md`,
  grades, then shows the card and the tags, in one go. It asks again after a reply that is not 1 to 4, three times at
  most; a question still without a reply counts as wrong. It runs only in a terminal the human types in, so an agent
  that runs it gets a refusal, not the questions.

For the agent, a global skill of about thirty lines describes the loop. It calls `cordee rope` at the start of the
batch and `cordee rope measure` at the end. A fresh reviewer on a smaller model works for each batch at L1 or L2. A
tool that cannot spawn a sub-agent reviews itself and says so.

No git hook: a global `core.hooksPath` masks every repo's `.git/hooks/`, and `pre-commit install` refuses to run
while it is set.

Optional team mode: the same files, plus one line in `AGENTS.md`.

## 10. What comes from v4

- `quiz.py`: multiple choice format, hashed key, offline grading, drawing of the right box. Changes: at most two
  questions (three over budget), the "I don't know" box, no `map` or `contract` levels. As in
  v4, `check` grades no quiz with a question left unticked and asks to save it.
- `journal.py`: the local journal, plus tags and tension.
- `size.py`: diff measurement, now giving zones, files and code lines without tests.
- `brief.newcomer`: familiarity by author, on a path prefix instead of a contract's paths.
- `contracts.SENSITIVE`: the kit's list, keeping agent instruction files, CI and IDE settings, dropping `cordee/`.

Dropped: contracts, drift, `map` and `contract` levels, trailers, the commit gate, the ledger, the cockpit, CI replay.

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
- A. In the agent's chat. Rejected: tokens, the author sees the answers, less readable.
- B. In `QUIZ.md`, in the editor or at the terminal. Chosen.

How a pending quiz is recalled:
- A. A global git hook. Rejected: it masks every repo's local hooks.
- B. The global skill, at the start of the next batch. Chosen.

## 12. What the rope does not do

Out of scope: a UI, voice, JSON output (the quiz's markdown already parses; JSON comes with a UI), LLM grading, team
metrics, trailers, a CI dependency, contracts, an orchestrator, streaks or badges.

Failures, even if it all works:
- the human cuts the rope;
- answers turn into a ritual, ticked without reading;
- the rope tightens for the agent's errors;
- anything about the person leaves the machine.

## 13. The 30-batch review

- The harness's share of tokens stays at 12% or less.
- At least 3 real errors were caught (`retry-batch`) that the checks had missed.
- The human answers at least one time in two (skips count against).
- The median quiz takes under two minutes.
- Under 20% of questions are tagged `unclear-question`.
- Each move to `taut` was justified: at the end, the human judges whether the next dive found a real gap.
- Delayed recall: at the end, the human explains 3 zones drawn at random, from memory.

If the LLM part fails, keep what costs no token: levels, the scope budget and the checks born from `tune-harness`.

## 14. Left to the builder

The slug's form, default doc patterns, detecting the current editor, the exact form of `See` links, exact command
names.

## 15. Settled on 2026-12-14

- Soft brake; quiz at the batch, before the commit; hybrid intent at no cost.
- No global git hook; no co-change concerns in phase 1; `QUIZ.md` as the only place to answer, two ways in, never in
  chat; a concise but clear card; refactor first among durable forms, with the subtraction rule; optional team mode.
- L0 may chain or commit locally, never push; 1 high question and 1 dive, one more only for a kept over-budget batch;
  a factual progress line, no streak; light clarification with defaults; Mermaid by default.
- A zone started `taut` stays so until three right high answers in a row; the strictest tension sets the budget;
  `cordee rope` takes the expected zones; `QUIZ.md` opens after the reviewer wrote it, the card kept apart until
  grading; `measure` after `retry-batch` is the human's choice.
