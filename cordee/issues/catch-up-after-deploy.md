# Nothing points to ADOPT once the deploy session is gone

Seen on 2026-11-18 in the field: after a deploy finished by hand, a new session went straight to a refactor. The repo
had code and an empty `cordee/` (template README, no contract, no issue), and nothing said the harness had not caught up
with the project.

Why: the catch-up exists (ADOPT in `guide/start.md`, `guide/discover.md`, `cordee discover`), but only step 8 of the
deploy leads there, in the deploy's own session. Afterwards `cordee next` says "Nothing to propose: no tracked file
changed." and `brief` says nothing.

Leads:
- `next` and `brief` see a harness not yet set up (`cordee/README.md` still holds the template's `# <Project>`): with
  code outside the kit, they point to ADOPT and `cordee discover`; without, to GENESIS. That stands until the map is
  committed.
- AGENTS.md: run `cordee next` at the start of a session too, not only once the code is written.
- With nothing changed, `next` names the first step of a batch (COMPILE step 1 of `cordee/WORKFLOW.md`) rather than
  "Nothing to propose": with the BMAD skills installed, a dev's "ok, go" after `next` started `bmad-build` (field,
  2026-11-18).
- README and GETTING-STARTED, for the human: after the deploy commit, ask the agent "adopt this repo"; what it reads,
  what it asks (settings, conventions), what it writes (map, coding style, issues), what it leaves for later
  (contracts, batch after batch).
- ADOPT ends by writing in `cordee/issues/` what it saw (missing tests, red CI, dead code) and asks the dev which comes
  first, into `cordee/roadmap.md`.

Where: `template/cordee/bin/harness/brief.py` (`next_step`, `brief`), `template/AGENTS.md`, `README.md` (First batch),
`template/cordee/GETTING-STARTED.md`, `template/cordee/guide/start.md`.
