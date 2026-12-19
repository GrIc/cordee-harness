# Cordee 5.0: rules, rope, bill

Version 3, 2026-12-16. Frames all of 5.0. The rope keeps its own spec, `docs/rope.md`; this one says where it sits,
what comes around it, and in which order. Replaces the frame of `cordee-v2-architecture-spec.md` and the "Not in this
plan" section of the rope's plan.

## 1. Intent

A developer works with coding agents. Three things wear them down: correcting the same things again and again, losing
track of what ships, and paying for help that does not help. Cordee 5.0 answers each one, and builds as little as it
can: what a maintained tool already does, Cordee hands to it.

1. Rules. The human's corrections, given in the chat or after a quiz, are kept as raw feedback, grouped into patterns
   as they recur, and only then become rules, soft before hard. Rules live in versioned packs, one per stack, that
   follow the person from repo to repo, from machine to machine and from agent to agent. The agent's code lines up
   with the human's way of working, and the human corrects less over time.
2. Rope. The human proves, batch by batch, that they understood what the agent shipped against their intent; the
   agent slows down where they lose track. Spec: `docs/rope.md`.
3. Bill. The harness costs less than what it catches, and what does not pay is cut. Quality first, then speed and
   volume, then the smallest cost that keeps both.

Success:
- the same correction rarely comes twice: open notes per 10 batches fall over the first 30 batches, paired with how
  often the same correction comes back and with the `retry-batch` rate (so stopping note-taking never looks like
  progress);
- no rule is hard before it has recurred, and a one-off correction never becomes a rule;
- the rope's criteria (`docs/rope.md` section 13), including commits where the rope never ran;
- the harness's share of tokens stays at 12% or less (section 6 says where the figure comes from).

Failures, even if it all works:
- a rule enters a pack without the human's yes, or a one-off correction hardens into a rule;
- a personal rule judges a teammate's lines, or a repo's CI comes to depend on Cordee;
- a pack only grows: no rule ever goes down or leaves;
- anything about the person, or about a repo they work on, leaves the machine.

## 2. Who and where

- Developers first. Each has their own packs (section 4) and their own rope state. Several people work on one repo,
  each with different packs: the repo holds nothing of Cordee, and its CI, shared by all, stays the repo's
  own.
- Horizon, not built: data scientists, product owners and managers. The design keeps the door open and no more: notes
  are words, packs are not tied to code, the rope's high question rests on an intent.
- Linux, macOS and Windows: the person works on all three. Everything new runs on the three, and CI tests it there.
  The Windows minors left from the final review are fixed when a real batch on Windows meets them (decision 136).
- Agents: Claude Code and Codex first. The install that links skills for six agents stays as it is; no new code for
  one more agent. Sandboxed agents get `~/.cordee` as a writable folder in their own settings (decision 135).

## 3. Delegate, do not build

| Need | Done by | Cordee's part |
|------|---------|---------------|
| Fetch and version packs | git: a clone per pack, a tag per version | none |
| Install and pin a pack's tools | mise: the pack's own `mise.toml`, run as `mise run -C <pack>` | none |
| Lint engines | ruff, ast-grep, ripgrep, the stack's own linter (rubocop, eslint, checkstyle...) | none |
| Run a pack's checks | the pack's mise task `check` | runs a baseline on touched files, keeps new findings |
| Skills on many agents | `cordee install`, the same links as the rope's skill | links each pack's skills |
| Order features, step back | a step-back prompt (kept as a skill in a pack) | none |
| Token measure | `/usage`, ccusage, `claude -p` JSON results | says where to read it |
| Memory of facts | each agent's own memory | none: a rule that must hold everywhere goes to a pack |
| Proof of comprehension | nothing found elsewhere in the review of 2026-12-14 | the rope |

ccusage reads the logs of Claude Code, Codex and OpenCode. `mise run -C <pack>` loads the pack's own `mise.toml`:
each pack keeps its tools, their versions and its tasks to itself, and nothing goes in the person's global mise config.

Rejected: a telemetry collector, `cordee hints` and `cordee collect` (the tools above do it); a rewrite in Go (Python
already runs on the three systems); reviewdog to filter findings to the diff (one more binary, for a baseline filter
of a few lines Cordee can write from git's base version and the batch's hunks, new files included); a pack per branch
of one repo (one clone checks out one branch, and a Python repo needs the common pack and the Python pack at once); a
pack's `mise.toml` as a fragment of the global mise config (every pack's `check` and `test` tasks would clash in every
repo, and a pack's tool versions would leak into the person's other repos); Cordee code to order a project's features
(a forge stores issues without ordering them, and a step-back prompt handles it with no code).

## 4. Rules

This section sets the target design. Step 5 (section 8) builds only the minimal part first: plain notes (no
`--insist`, no `--against`, no routing between packs), one pack, `cordee lint` on the diff with a baseline, and
consolidation as a prompt run only once real notes exist. Multiple packs, note routing, `--insist`, `--against`,
demotion and 90-day expiry wait for the 30-batch review and real notes that need them.

### 4.1 Packs

A pack is a git repository the person owns, versioned by tags: `cordee-common-pack` for what holds in any stack,
`cordee-python-pack`, `cordee-java-pack` and so on. Step 5 starts with one pack covering the person's current stack
and common rules, and splits later once real use calls for it. Each installed pack is a folder of `~/.cordee/packs/`,
a clone checked out at a tag, or a link to the person's working copy. `git pull` or `git checkout <tag>` moves it;
`cordee install` links what is new.

A pack holds, and only `pack.yml` and `mise.toml` are required:
- `pack.yml`: `name:`, and `files:`, the files it judges, in the forms of `config.yml` (a file, a folder ending with
  `/`, a regular expression between slashes). No `files:` means every file: the common pack, or the single first pack.
- `mise.toml`: the pinned tools; a task `check`, run as `mise run -C <pack> check -- <absolute paths>`, which prints
  each finding on one line, `path:line[:col]: <rule> <message>`, the first word of the message naming the rule (the
  form ruff `concise`, rubocop `emacs` and `rg --vimgrep` print, the pack adding the name where the tool does not);
  a task `test`, which proves each check rule fires on a sample that breaks it and not on one that keeps it, both
  under `fixtures/`, and that every rule firing on the samples is listed in `rules.tsv`.
- `rules.tsv`: the pack's rules, one per line, tab-separated: name, level (`silver` or `gold`), form (`lint`,
  `ast-grep`, `ripgrep`, `principle`), the date of its last change of level, the number of notes it rests on.
- `principles.md`: the rules no check can hold, under `## Gold` then `## Silver`, 40 lines at most.
- `skills/`: the person's skills for that stack, and anything an agent reads as a skill (such as a step-back prompt
  to order features).

`cordee install` links each pack's skills into the agents' skill folders, as it links the rope's skill (symlinks,
junctions on Windows). A pack's tools and tasks stay in its folder: nothing goes in the person's global mise config.

A pack carries rules, never feedback: nothing in a pack names a repo, a path or code of the repos the person worked
on. A pack can be public.

### 4.2 Bronze, silver, gold

Feedback ripens before it binds.

- Bronze: a note, the human's correction as they said it, in its context (section 4.3). Most stay bronze: a
  correction for one file or one moment ("no comment in this file") is no rule. Bronze is local and private.
- Silver: a pattern, several bronze notes of a kind grouped at a consolidation (section 4.5), written in general words
  in a pack. Silver advises: a principle the agent reads, or a check whose findings `cordee lint` shows as advice,
  without failing.
- Gold: a silver rule that kept being confirmed. Gold binds: a check whose findings fail `cordee lint`, or, when no
  check can hold it, a principle under `## Gold`.

Target moves, proposed at a consolidation and made only on the human's yes (starting values, to recalibrate at the
30-batch review; demotion and 90-day expiry wait until after that review):
- bronze to silver: two notes of a kind from two batches, or one the human insisted on (said again, said "always" or
  "never", or asked for a rule);
- silver to gold: two more notes of the kind since it became silver, or one insisted on, and no note against it;
- one level down: two notes against a rule (the human agreed that its finding was wrong), gold to silver, silver out;
- a bronze note alone of its kind after 90 days is dropped: it was a one-off.

### 4.3 Notes

Bronze lives in `~/.cordee/notes.tsv`, append-only, never leaving the machine.

In step 5 (minimal): one line per note (id, time, workspace slug, place as `path:line`, a zone or `-`, and the human's
words) and one line per closing (id, time, outcome: `silver`, `gold`, `project`, `dropped`).
- From the chat: when the human corrects how the agent did something, the agent runs
  `cordee note '<the human's words>' [path:line]`, says "noted" in one line, then applies the fix. It does not ask
  whether to note, and does not write a rule then.
- From the rope: the words of a `tune-harness` tag become a note too.
- `cordee note` lists the open notes; `cordee rope` prints one line when some are open.

After the 30-batch review, once real notes call for them, notes gain three fields and options:
- strength (`said` or `insisted`, via `--insist`) when the human insisted;
- `against` (a rule's name or `-`, via `--against <rule>`) when the human agreed a finding of `cordee lint` was wrong;
- `pack` routing: a note goes to the pack whose `files:` match its place, a stack pack before the common one; a note
  against a rule goes to that rule's pack; with no place, to the common pack.

### 4.4 Checking a batch

`cordee lint` runs each installed pack's `check` on the batch's files that pack judges (those `cordee rope measure`
counts, except deleted and binary ones) and on the base (`HEAD`) version of those same files that existed before the
batch, keeping only the findings that are new. A new file counts whole; a finding on an unchanged line that was already
present at its base line in `HEAD` is dropped. This baseline works for every function-level rule (such as `C901`,
reported on the `def` line rather than on the branch added inside the function) and every tool, costs little because it
only covers touched files, and avoids special cases tied to a tool or a language.

A rule's level comes from its pack's `rules.tsv`; a rule not listed there is silver, since nothing binds before the
human's yes. It prints the gold findings, then the silver ones as advice, at most 30 lines in all, then a count; it
exits 1 when a gold finding is left, else 0. With no finding, or no pack, it prints nothing. No token.

It never reports a pre-existing finding on a teammate's code: a personal rule judges only what the batch introduces.
The repo's own checks keep running as the repo says, in the agent's loop and in CI.

The rope's skill runs `cordee lint` with the project's checks during the batch and before `cordee rope measure`. The
agent fixes the gold findings and weighs the advice; when it thinks a finding is wrong, it says so to the human, who
decides, and a note follows if they agree.

At the start of a batch, `cordee rope` prints the principles of the packs that judge at least one file of the repo:
gold first, then silver.

### 4.5 Consolidating

Consolidation stays a plain prompt, run only once real notes exist, on the human's go, when `cordee rope` shows notes
waiting and at each 30-batch review. Shipping a dedicated `consolidate` skill waits until real notes show what it
needs. In a roped batch in the pack's repo, the agent:

1. reads the open notes (`cordee note`, or `cordee note --pack <name>` once multi-pack routing exists) and the pack's
   `rules.tsv`;
2. groups the notes of a kind, and sets each group against the moves of section 4.2;
3. proposes each move, in the cheapest durable form for a new silver or gold rule: an existing linter rule switched
   on or tuned, an ast-grep rule, a ripgrep pattern, and a principle last, within its 40 lines; or says the group
   belongs to a project, not the pack (a refactor or a test of that project's code, or a rule its team should share,
   then an ordinary change of the project, proposed to the team);
4. writes the rules in general words, with no repo, path or code from the notes;
5. finds the principle that a new check makes useless, and proposes to delete it;
6. writes nothing without the human's yes, gives each new check its two fixtures, runs `mise run test`, and closes the
   notes with `cordee note done <ids> <outcome>`.

### 4.6 Seed

In step 5, the single first pack starts from prose the person already wrote, each line becoming bronze, silver or
nothing, on the human's yes: `~/.claude/CLAUDE.md` (its writing rules are patterns on added lines: long dashes,
arrows, accented capitals, emojis), the personal part of `cordee/coding-style.md` set aside when atlas left 4.x
(step 3), and the two corrections of 2026-12-16:
- closed sets of values as enums, never bare strings compared: a principle. Ruff `PLR2004` with
  `lint.pylint.allow-magic-value-types = []` finds 62 comparisons in `src/cordee` today, a third of them noise
  (`os.name == "nt"`, `"."`, `"--keep"`): a check waits for a consolidation, in a form aimed at the pattern, such as a
  name compared to three string literals or more;
- no cascade of branches: ruff `C901` at 8, a check (judged through the baseline of section 4.4); 7 functions over it
  in `src/cordee` today; `diff.measure` passes, and its fix (read git's machine formats, `--numstat`, rather than
  parse a diff by hand) is a principle.

Prose the person wrote and kept for months counts as confirmed habit: it may start silver, never gold.

### 4.7 Rope spec changes

- `docs/rope.md` section 13 (`cordee rope review`, step 2): a zero-token skipped-rope detector compares `git log`
  commits against the local journal. Decision 132 already catches a batch measured above L0 and committed without its
  quiz; this catches the remaining risk, an agent that never calls `cordee rope` at all, so the 30-batch review counts
  real coverage instead of only the batches where the rope ran.
- `docs/rope.md` section 7 (step 5): a `tune-harness` tag feeds the notes; its durable form follows section 4.5. The
  rope's skill follows.

## 5. Rope

`docs/rope.md`, frozen in behavior until its 30-batch review, but for section 4.7 above and what its first real uses
called for: the quiz in the human's language, what was done before the questions (decision 138), the quiz in the
conversation, with no reviewer and no command for the human (decision 140), questions on situations of use and a lesson
on "I don't know" (decision 143), a bypass when the human has no time (decision 144), then questions a few words
answer (decision 145), leaving one repo (decision 146), and an intent gap graded as the code's (decision 147). A
refactor that keeps its behavior is allowed. The human, never the agent, gives the answer; a later voice add-on can
follow the same rule. Past the 30-batch review, the rope heads for a fleet of agents that merge alone (decision 147).

## 6. Bill

- Measure, delegated: the harness's share in `/usage` or ccusage, read at the 30-batch review.
- Where 12% comes from: a target set in the review of 2026-12-14, half of the 24% of tokens the 4.x reviewer took
  over the kit's last 10 batches. No outside source gives a figure; it is recalibrated at the first review.
- Levers Cordee owns, all without token: silence at L0; a quiz in the conversation, with no sub-agent; checks
  instead of prose (a principle turned into a check costs no more tokens in any later session); principles capped at
  40 lines per pack and printed only for packs that judge the repo; `cordee lint` capped at 30 lines.
- At each 30-batch review: the quiz's tokens per `retry-batch` catch, and a pruning pass on what the agent loads
  each session (skills, MCP servers, instruction files), using `/usage`'s own advice. Cut what did not pay.

## 7. Deploy on a repo

Once per machine:
1. Clone `cordee-harness`, run `bin/cordee install` (`py -3 bin\cordee install` on Windows).
2. Clone each pack into `~/.cordee/packs/` at the tag you want (or link your working copy there), run `mise install`
   in it, then `cordee install` again to link its skills.
3. A sandboxed agent writes `~/.cordee` once told so. Create the folder first (`mkdir -p ~/.cordee`), then give
   its absolute path: Claude Code, `"permissions": {"additionalDirectories": ["/home/<you>/.cordee"]}` in
   `~/.claude/settings.json`, which covers its file tools and its sandboxed commands; Codex,
   `writable_roots = ["/home/<you>/.cordee"]` under `[sandbox_workspace_write]` in `~/.codex/config.toml`.

On a repo: nothing to add. Open the agent there and ask for a change.

A repo on an older kit (Cordee 4.x in `cordee/`, SDD-Fabrik in `sdd/`): the global git hooks still run its
`cordee/bin/cordee` or `sdd/bin/sdd` when they find it, and its `AGENTS.md` sends the agent to the old workflow, so the
human would be quizzed twice. Leave the old kit first, in one batch of that repo:
- remove the kit's machinery: `bin/`, `guide/`, the workflow, reference and getting-started files, `config.yml`, the
  `AGENTS.md` section between its markers, the CI job that runs the kit;
- keep the project's knowledge (decisions, architecture, product, roadmap, issues) in the repo, with its links fixed;
- triage the coding style: the project's rules stay in the repo, the person's are set aside to seed the pack
  (section 4.6);
- when the kit's job was the CI's only one, give the CI the repo's tests in the same batch.

## 8. Order

Stopped after step 2 by decision 148: the owner moved to agents-kit, and the steps below are not run.

0. Unknit: the sandbox redesign stops (decision 135), the frame is set (decision 136), the handoff says so. Done
   2026-12-16.
1. First roped batches on Cordee: install on this machine, then run the two small corrections of section 4.6 (enums,
   `--numstat`) as roped batches on this repo.
2. Skipped-rope detector: add the zero-token check comparing `git log` to the local journal in `cordee rope review`,
   so silent skips are measured before the field test.
3. Atlas leaves 4.x: strip the old kit in one batch (section 7), with no new Cordee code, so global hooks and
   `AGENTS.md` stop invoking 4.x.
4. Ten roped batches on atlas: real product batches with the rope as it stands, building nothing new in Cordee, on
   Linux and on Windows. Use a step-back prompt if the order of features gets in the way. Try by hand the
   situations of use stated before coding (decision 147, point a).
5. Minimal rules system: plain notes (no `--insist`, `--against` or routing), one pack, `cordee lint` on the diff
   with a baseline, principles at batch start, and the seed of that one pack. Consolidation stays a prompt, run only
   once real notes exist.
6. The 30-batch review: rope review (including unroped commits), bill review, open notes paired with recurring
   corrections and `retry-batch` rate, and a first consolidation of real notes. Only after that: multiple packs and
   note routing, `--insist` and `--against`, rule demotion, 90-day expiry; and, if a second person installs Cordee, a
   package (`pyproject.toml`, `uv tool` or mise) and `npx skills`.

## 9. Left to the builder

The exact output of `cordee lint`, `cordee note` and the unroped-commits lines of `cordee rope review`, the 30-line
cap, how base files are materialized for the baseline, how a note's kind is grouped at consolidation, the layout of a
pack beyond what section 4.1 fixes.

## 10. Settled on 2026-12-16

- Three parts, rules first in leverage; the rope frozen until its review (save the skipped-rope detector and
  `tune-harness` feeding notes); the bill delegated but for its levers.
- Prove before building: two small batches on Cordee, the skipped-rope detector, atlas leaving 4.x, then ten real
  roped batches on atlas before writing any rules code.
- Minimal rules first: plain notes, one pack, `cordee lint` with a baseline on `HEAD` versions of touched files,
  consolidation as a prompt once notes exist. Multiple packs, routing, `--insist`, `--against`, demotion and 90-day
  expiry wait until after the 30-batch review.
- Developers first; data scientists, product owners and managers on the horizon.
- Linux, macOS and Windows; no new per-agent code; no sandbox redesign; packaging waits for a second person.
- Feedback ripens from bronze (local notes) to silver (advice) to gold (binding), only on the human's yes, and goes
  back down when it is wrong; a one-off correction is dropped.
- A rule a pack turns on without listing it advises: nothing binds before the human's yes.
- Ordering features in a project needs no Cordee code: a step-back prompt (kept as a pack skill) is enough.
- Open notes per 10 batches is paired with recurring corrections and `retry-batch` rate so silence cannot mislead.
