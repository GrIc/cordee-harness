# Cordee 5.0: rules, rope, bill

Version 2, 2026-12-16. Frames all of 5.0. The rope keeps its own spec, `docs/rope.md`; this one says where it sits,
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
- the same correction rarely comes twice: open notes per 10 batches fall over the first 30 batches;
- no rule is hard before it has recurred, and a one-off correction never becomes a rule;
- the rope's criteria (`docs/rope.md` section 13);
- the harness's share of tokens stays at 12% or less (section 6 says where the figure comes from).

Failures, even if it all works:
- a rule enters a pack without the human's yes, or a one-off correction hardens into a rule;
- a personal rule judges a teammate's lines, or a repo's CI comes to depend on Cordee;
- a pack only grows: no rule ever goes down or leaves;
- anything about the person, or about a repo they work on, leaves the machine.

## 2. Who and where

- Developers first. Each has their own packs (section 4) and their own rope state. Several people work on one repo,
  each with different packs: the repo holds nothing of Cordee, and its CI, shared by all, stays the repo's own.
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
| Run a pack's checks | the pack's mise task `check` | picks the batch's files, keeps findings on its lines |
| Skills on many agents | `cordee install`, the same links as the rope's skill | links each pack's skills |
| Token measure | `/usage`, ccusage, `claude -p` JSON results | says where to read it |
| Memory of facts | each agent's own memory | none: a rule that must hold everywhere goes to a pack |
| Proof of comprehension | nothing found elsewhere in the review of 2026-12-14 | the rope |

ccusage reads the logs of Claude Code, Codex and OpenCode. `mise run -C <pack>` loads the pack's own `mise.toml`:
each pack keeps its tools, their versions and its tasks to itself, and nothing goes in the person's global mise config.

Rejected: a telemetry collector, `cordee hints` and `cordee collect` (the tools above do it); a rewrite in Go (Python
already runs on the three systems); reviewdog to filter findings to the diff (one more binary, for a filter of a few
lines Cordee can write from data it already has: the batch's hunks, new files included); a pack per branch of one repo
(one clone checks out one branch, and a Python repo needs the common pack and the Python pack at once); a pack's
`mise.toml` as a fragment of the global mise config (every pack's `check` and `test` tasks would clash in every repo,
and a pack's tool versions would leak into the person's other repos).

## 4. Rules

### 4.1 Packs

A pack is a git repository the person owns, versioned by tags: `cordee-common-pack` for what holds in any stack,
`cordee-python-pack`, `cordee-java-pack` and so on. Each installed pack is a folder of `~/.cordee/packs/`, a clone
checked out at a tag, or a link to the person's working copy. `git pull` or `git checkout <tag>` moves it; `cordee
install` links what is new.

A pack holds, and only `pack.yml` and `mise.toml` are required:
- `pack.yml`: `name:`, and `files:`, the files it judges, in the forms of `config.yml` (a file, a folder ending with
  `/`, a regular expression between slashes). No `files:` means every file: the common pack.
- `mise.toml`: the pinned tools; a task `check`, run as `mise run -C <pack> check -- <absolute paths>`, which prints
  each finding on one line, `path:line[:col]: <rule> <message>`, the first word of the message naming the rule (the
  form ruff `concise`, rubocop `emacs` and `rg --vimgrep` print, the pack adding the name where the tool does not);
  a task `test`, which proves each check rule fires on a sample that breaks it and not on one that keeps it, both
  under `fixtures/`, and that every rule firing on the samples is listed in `rules.tsv`.
- `rules.tsv`: the pack's rules, one per line, tab-separated: name, level (`silver` or `gold`), form (`lint`,
  `ast-grep`, `ripgrep`, `principle`), the date of its last change of level, the number of notes it rests on.
- `principles.md`: the rules no check can hold, under `## Gold` then `## Silver`, 40 lines at most.
- `skills/`: the person's skills for that stack, and anything an agent reads as a skill.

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

Moves, proposed at a consolidation and made only on the human's yes (starting values, to recalibrate at the 30-batch
review):
- bronze to silver: two notes of a kind from two batches, or one the human insisted on (said again, said "always" or
  "never", or asked for a rule);
- silver to gold: two more notes of the kind since it became silver, or one insisted on, and no note against it;
- one level down: two notes against a rule (the human agreed that its finding was wrong), gold to silver, silver out;
- a bronze note alone of its kind after 90 days is dropped: it was a one-off.

### 4.3 Notes

Bronze lives in `~/.cordee/notes.tsv`, append-only, one line per note: id, time, workspace slug, pack, strength
(`said` or `insisted`), against (a rule's name, or `-`), place (`path:line`, a zone, or `-`), the human's words; and
one line per closing: id, time, outcome (`silver`, `gold`, `project`, `dropped`). It never leaves the machine.

- From the chat: when the human corrects how the agent did something, the agent runs
  `cordee note '<the human's words>' [path:line]`, with `--insist` when the human insisted, and says "noted" in one
  line, then applies the fix. It does not ask whether to note, and does not write a rule then.
- Against a rule: when the human agrees that a finding of `cordee lint` was wrong, the agent runs
  `cordee note '<why>' <path:line> --against <rule>`.
- From the rope: the words of a `tune-harness` tag become a note too.
- Routing: a note goes to the pack whose `files:` match its place, a stack pack before the common one; a note against
  a rule goes to that rule's pack; with no place, to the common pack.
- `cordee note` lists the open notes by pack; `cordee rope` prints one line when some are open, the count per pack.

### 4.4 Checking a batch

`cordee lint` runs each installed pack's `check` on the batch's files that pack judges (the files of `cordee rope
diff`, except deleted and binary ones), and keeps only the findings on lines the batch adds or changes: a new file
counts whole. A rule's level comes from its pack's `rules.tsv`; a rule not listed there is silver, since nothing
binds before the human's yes. It prints the gold findings, then the silver ones as advice, at most 30 lines in all,
then a count; it exits 1 when a gold finding is left, else 0. With no finding, or no pack, it prints nothing. No token.

It never reports a line the batch did not touch: a personal rule judges the person's batch, never a teammate's code.
The repo's own checks keep running as the repo says, in the agent's loop and in CI.

The rope's skill runs `cordee lint` with the project's checks during the batch and before `cordee rope measure`. The
agent fixes the gold findings and weighs the advice; when it thinks a finding is wrong, it says so to the human, who
decides, and a note against the rule follows if they agree.

At the start of a batch, `cordee rope` prints the principles of the packs that judge at least one file of the repo:
gold first, then silver.

### 4.5 Consolidating

A batch in one pack's repo, roped like any batch, on the human's go, when `cordee rope` shows notes waiting for that
pack, and at each 30-batch review. Cordee ships the skill that drives it, `consolidate`, beside `rope`. The agent:

1. reads the pack's open notes (`cordee note --pack <name>`) and its `rules.tsv`;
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

The packs start from prose the person already wrote, each line becoming bronze, silver, gold or nothing, on the
human's yes: `~/.claude/CLAUDE.md` (its writing rules are patterns on added lines: long dashes, arrows, accented
capitals, emojis; the common pack), the personal part of `cordee/coding-style.md` in atlas, and the two corrections of
2026-12-16 (the Python pack):
- closed sets of values as enums, never bare strings compared: a principle. Ruff `PLR2004` with
  `lint.pylint.allow-magic-value-types = []` finds 62 comparisons in `src/cordee` today, a third of them noise
  (`os.name == "nt"`, `"."`, `"--keep"`): a check waits for a consolidation, in a form aimed at the pattern, such as a
  name compared to three string literals or more;
- no cascade of branches: ruff `C901` at 8, a check; 7 functions over it in `src/cordee` today; `diff.measure`
  passes, and its fix (read git's machine formats, `--numstat`, rather than parse a diff by hand) is a principle.

Prose the person wrote and kept for months counts as insisted on: it may start silver, never gold.

### 4.7 Rope spec changes

`docs/rope.md` section 7: a `tune-harness` tag feeds the notes; its durable form follows section 4.5. The rope's
skill follows.

## 5. Rope

`docs/rope.md`, frozen in behavior until its 30-batch review, but for section 4.7 above. A refactor that keeps its
behavior is allowed.

## 6. Bill

- Measure, delegated: the harness's share in `/usage` or ccusage, read at the 30-batch review.
- Where 12% comes from: a target set in the review of 2026-12-14, half of the 24% of tokens the 4.x reviewer took
  over the kit's last 10 batches. No outside source gives a figure; it is recalibrated at the first review.
- Levers Cordee owns, all without token: silence at L0; a fresh reviewer on a smaller model, with no history; checks
  instead of prose (a principle turned into a check costs no more tokens in any later session); principles capped at
  40 lines per pack and printed only for packs that judge the repo; `cordee lint` capped at 30 lines.
- At each 30-batch review: the reviewer's tokens per `retry-batch` catch, and a pruning pass on what the agent loads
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
- triage the coding style: the project's rules stay in the repo, the person's become seed for the packs (section 4.6);
- when the kit's job was the CI's only one, give the CI the repo's tests in the same batch.

## 8. Order

0. Unknit: the sandbox redesign stops (decision 135), the frame is set (decision 136), the handoff says so. Done
   2026-12-16.
1. Real use at once: install on this machine; the first roped batches are on Cordee itself, starting with the two
   corrections of section 4.6 done by hand.
2. Rules: notes, `cordee lint` with levels, packs installed and linked, the `consolidate` skill, the seed of the
   common and Python packs.
3. Atlas leaves 4.x and runs on 5.0; real batches there and on Cordee, on Linux and on Windows.
4. After 30 real batches: the rope's review, the bill's review, a first consolidation of every pack. Then, if a
   second person installs Cordee: a package (`pyproject.toml`, `uv tool` or mise), `npx skills`.

## 9. Left to the builder

The exact output of `cordee lint` and `cordee note`, the 30-line cap, how a note's kind is grouped at consolidation,
the layout of a pack beyond what section 4.1 fixes.

## 10. Settled on 2026-12-16

- Three parts, rules first in leverage; the rope frozen until its review; the bill delegated but for its levers.
- Developers first; data scientists, product owners and managers on the horizon.
- Linux, macOS and Windows; no new per-agent code; no sandbox redesign; packaging waits for a second person.
- Feedback ripens from bronze (local notes) to silver (advice) to gold (binding), only on the human's yes, and goes
  back down when it is wrong; a one-off correction is dropped.
- Rules live in versioned packs, one repo per stack plus a common one, holding rules and skills; each pack runs its
  checks with its own mise config, `cordee install` links its skills; notes and rules are filed by pack.
- A rule a pack turns on without listing it advises: nothing binds before the human's yes.
