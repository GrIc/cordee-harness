# Cordee product intent

Coding agents write code faster than a team can review it. Cordee keeps human understanding ahead of agent output and
turns every human correction into a mechanical check, so the harness asks fewer questions as the repository matures.

Core thesis: **thin prompt, thick environment**. Instructions in `AGENTS.md` stay short; team judgment lives in tests,
lint rules, short module contracts, and git hooks that enforce themselves without filling the context window.

## Four layers and ownership boundary

1. **Open standards**: `AGENTS.md`, MCP, Agent Skills (maintained across vendors).
2. **Agent tools**: Claude Code, Codex, Antigravity, opencode, Kilo Code (used as shipped).
3. **Light specs**: short module contracts (`<= 50` lines) and concise ADRs (`decisions.md`).
4. **Cordee overlay**: the only layer Cordee maintains - git hooks, contracts drift/impact checks, project piloting, and
   human understanding quizzes whose corrections become checks.

Rule: when an upstream tool ships something Cordee does, delete Cordee's version.

## Understanding layers (Gold, Silver, Bronze)

Understanding coverage aims at the floor plan, not every nail:

- **Gold (`map`)**: the system floor plan (`cordee/README.md`, module graph and dependencies), owned by the human.
- **Silver (`contract`)**: one short contract per module (`cordee/modules/<module>.md`) and its decisions, kept in sync
  with code by drift checks.
- **Bronze (`code`)**: implementation and tests, quizzed only on sensitive, `risk: high`, or `manual` modules, or when a
  developer onboards on an unfamiliar module.

## Upstream piloting

Before letting agents run several batches, the developer sees and shapes the work in plain files:

- Project status: each module's state (`done`, `wip: X batches remaining`, `defined`, `to define`), upcoming roadmap
  items with the modules they touch, and collected issues not yet planned.
- Issue triage: collect issues in `cordee/issues/`, prioritize them, and merge duplicates.
- Roadmap and batch chaining: turn issues into ordered changes in `cordee/changes/<slug>.md`, naming impacted modules
  and batch count (`~batch-lines` each), so the developer can launch an agent on a feature or up to a chosen milestone.

## Supervision modes (`manual`, `supervised`, `auto`)

A repository sets its supervision mode, and a module can declare a stricter one (`auto < supervised < manual`):

- **`manual`**: per-commit cadence (Cordee's classic mode, suited to juniors, onboarding, or critical modules). The
  human reviews, answers the quiz close to the code, and commits each batch.
- **`supervised`**: feature/branch cadence. The agent chains the planned batches on a feature branch or worktree while
  hooks enforce drift, size, tests, and refuse agent commits directly on the default branch (`git push` stays denied to
  agents). The loop finishes the whole feature without pausing mid-feature; then one consolidated end-of-feature quiz
  checks high-level structural and functional understanding (Gold/Silver) and automatically zooms into `code` (Bronze)
  questions scaled by risk for any sensitive, `risk: high`, or `manual` module touched. Locally, `pre-push` guards
  before unquizzed work leaves the machine (covering both local merge to `main` plus push and feature-branch push for a
  PR/MR), and CI audits the PR/MR range.
- **`auto`**: target state once tests, lint rules, and contracts carry the team's judgment. Batches pass on mechanical
  checks alone, with occasional spot-checks and automatic reopening when a human correction appears; touching a
  `supervised` or `manual` module in an `auto` repository still triggers the `supervised` end-of-feature quiz.

## Correction routing and convergence

In both `manual` and `supervised`, every human correction on a quiz routes immediately before closing the batch or
feature:

1. **Check** (preferred): a test or lint rule run locally and required in CI.
2. **Note**: a contract criterion, ADR, or project rule only when no mechanical check can express it.
3. **Drop**: a one-off that is not a lasting lesson.

As checks accumulate and categories of choices are repeatedly confirmed, the harness asks fewer questions per feature
until `auto` is earned.

## Success measure and non-goals

- **Success**: questions per feature trend toward zero while the developer can still explain the system's structure,
  behavior, and critical paths.
- **Non-goals**: no agent wrapper, daemon, proxy, or LLM call inside git hooks; no test runner or forge workflow
  automation; no per-developer scoring, velocity tracking, or ranking.
