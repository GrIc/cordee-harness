# Supervision modes: manual, supervised and auto

Why: decision 109 added `quiz: off | feedback | gate` at commit level, where `feedback` still asked a quiz at every
commit and dropped `QUIZ.md` on commit without routing corrections. What teams actually need is a supervision mode that
governs **execution cadence** (`manual`, `supervised`, `auto`) while keeping per-module stricter overrides and composite
risk-scaled zoom. In `supervised`, an agent chains a feature's sequential batches on a feature branch without stopping
the human at every commit, finishes the loop, and then presents one consolidated high-level quiz (structural and
functional, plus Bronze `code` questions for any sensitive, `risk: high`, or `manual` module touched) before the work
leaves the machine.

User scenarios:
- A team sets `mode: manual` (or puts a critical module at `mode: manual`) for juniors, onboarding, or high-stakes code:
  every agent batch goes through a commit-level quiz and human commit as before.
- A team sets `mode: supervised` at repo level and launches a 5-batch feature where batch 3 touches a sensitive or
  `risk: high` module: the agent chains all 5 batches on a feature branch (protected by drift, size, tests, and a hook
  blocking agent commits on the default branch), finishes the loop, and hands off one consolidated quiz over
  `base..HEAD` covering structural/functional changes (Gold/Silver) plus targeted `code` questions (Bronze) on the
  critical module.
- Locally, `pre-push` blocks pushing unquizzed `supervised` agent commits (whether pushing a feature branch for a PR/MR
  or pushing `main` after a local merge), and CI `cordee audit --range base..tip` summarizes feature quiz coverage on
  the PR/MR.
- A team sets `mode: auto` on a mature repo or module whose checks carry its rules: batches run on mechanical checks
  alone without a blocking quiz.
- On a first deploy, `cordee deploy --mode manual|supervised|auto` (and the interactive prompt) lets the team choose its
  starting supervision mode.

## Replace commit-level quiz feedback with supervision modes (checks)

- `mode: manual | supervised | auto` in `cordee/config.yml` and a contract's front matter (`manual` by default),
  superseding commit-level `quiz: feedback`. A module never weakens the repo's mode (`auto < supervised < manual`):
  touching a `supervised` or `manual` module in an `auto` repo raises the feature to `supervised`, and inside a
  `supervised` feature loop a `manual` module raises end-of-feature quiz depth to Bronze `code` rather than pausing
  mid-feature.
- In `supervised` and `auto`, the commit hook refuses agent commits directly on the default branch (`main`/`master`) so
  multi-batch agent loops always run on a feature branch or worktree, while still enforcing drift, size, and structural
  checks on every intermediate commit.
- `cordee deploy` accepts `--mode manual|supervised|auto` and asks it on an interactive first deploy.

## Consolidated end-of-feature quiz over a commit range (quiz)

- `cordee quiz --range <base>..HEAD` (or equivalent range audit/fingerprint) grades one consolidated `QUIZ.md` covering
  all commits of a feature branch, focusing on high-level structural and functional understanding (`map` / `contract`)
  without requiring per-batch detail logs.
- Any sensitive, `risk: high`, or `mode: manual` module touched anywhere in `<base>..HEAD` automatically requires
  targeted `code` questions scaled by its risk (full hunk coverage at `risk: high`), while the loop still finishes
  without pausing mid-feature.
- Passing the feature quiz stamps the closing or merge commit (or records a verified range stamp) so `pre-push` and CI
  recognize the feature as quizzed.

## Guard supervised features at push and summarize them in CI (checks)

- The `pre-push` hook checks pushed ranges for `supervised` agent commits lacking a passed feature quiz (or explicit
  bypass), working uniformly for feature-branch pushes (PR/MR) and post-merge pushes to `main`.
- `cordee audit --range <base>..<tip>` recognizes feature-level quiz stamps alongside per-commit trailers and reports
  the PR/MR summary without false negatives on intermediate `supervised` commits.

## Clarify waived per-commit quizzes in next (brief)

- `cordee next` handles waived per-commit quizzes clearly (including `risk: none`, `supervised` intermediate commits,
  and `mode: auto`) without silently skipping the fresh review or misleading agents.
