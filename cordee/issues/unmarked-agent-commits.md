# An agent that ignores AGENTS.md commits as the human

Seen on 2026-11-18 in the field: after a half deploy, a refactor session on Kilo Code and Gemma 4 26B wrote code with
no quiz, then, asked for one, wrote a `QUIZ.md` of its own. The dev committed without any refusal.

Why: the gate only knows an agent batch from what the agent writes. A commit without `Agent-Assisted: yes`, an agent
`Co-Authored-By` or a key for the staged tree is the human's: no quiz, drift and size as warnings only
(`template/cordee/bin/harness/hooks.py:45`, `checks.py:115`). Without the hook, nothing runs at all, and CI replays
drift and size and only sums up the quiz trailers (decision 96).

Leads:
- README says what holds with a model that does not follow AGENTS.md: the hooks and CI, not the quiz.

Where: `template/cordee/bin/harness/hooks.py`, `brief.py`, the CI files of the template.
