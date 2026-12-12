# Project piloting: module status, issue triage and chained feature plans

Why: before asking an agent to execute a whole feature across several sequential batches, a developer needs a clear,
deterministic picture of the repository - which modules are done, in progress, defined, or still to define, what the
upcoming roadmap touches, and which issues are still unplanned. Today `cordee brief` only lists waiting reviews and
worktrees, issues pile up in `cordee/issues/` without triage, and `cordee/changes/` plans lack concrete user journeys
and human checkpoints (which caused a multi-batch run on `zoom-cursor` to ship green commits that missed the intended
UX).

User scenarios:
- A developer runs `cordee status` and sees every module's state (`done`, `wip: N batches left`, `defined`,
  `to define`), the planned roadmap items with the modules each will touch and how many batches remain, and the
  unplanned issues in `cordee/issues/`.
- A developer asks an agent to triage `cordee/issues/`: collect new items, prioritize them, and merge duplicates into
  clean issue files.
- A developer asks an agent to build the roadmap from collected issues: the agent groups them into `cordee/changes/`
  files, names the impacted modules, chains single-module batches sized around `batch-lines`, and announces the batch
  count before starting.
- A developer asks an agent to execute a feature or advance up to a chosen roadmap milestone, knowing upfront how many
  batches it represents.

## Show module status, planned roadmap and unplanned issues (brief)

- `cordee status` prints three sections from git and `cordee/` without calling an LLM: modules with their state
  (`done`, `wip: N batches left` from open `cordee/changes/*.md` sections naming that module, `defined` when a contract
  exists with no code yet, `to define` for ungoverned source folders), upcoming roadmap changes with their impacted
  modules and remaining batch counts, and unplanned files in `cordee/issues/`.
- `cordee brief` surfaces a one-line pointer when unplanned issues pile up without a change carrying them.

## Triage issues and chain feature batches in PLAN (no module)

- `template/cordee/guide/plan.md` defines how to collect, prioritize, and deduplicate `cordee/issues/`, and how to build
  ordered `cordee/changes/<slug>.md` plans from issues, stating impacted modules, batch order, and estimated batch count
  (`~batch-lines`).
- Every `cordee/changes/<slug>.md` includes concrete user scenarios and where the human checkpoint sits before batches
  begin, so autonomous loops do not drift from product intent.
- `template/cordee/WORKFLOW.md` lets the human ask an agent to execute a feature or advance up to a chosen roadmap
  milestone after the agent announces the batch count and modules touched.
