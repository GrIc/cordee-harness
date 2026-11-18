# An agent that ignores AGENTS.md commits as the human

Seen on 2026-11-18 in the field: after a half deploy, a refactor session on Kilo Code and Gemma 4 26B wrote code with
no quiz, then, asked for one, wrote a `QUIZ.md` of its own. The dev committed without any refusal.

Why: the gate only knows an agent batch from what the agent writes. A commit without `Agent-Assisted: yes`, an agent
`Co-Authored-By` or a key for the staged tree is the human's: no quiz, drift and size as warnings only
(`template/cordee/bin/harness/hooks.py:45`, `checks.py:115`). Without the hook, nothing runs at all, and CI replays only
drift and size.

Leads:
- `cordee next`, `brief` and `audit` install the hooks when missing, and say so.
- A `QUIZ.md` staged or at the root with no key for the staged tree is refused: it is not a Cordee quiz.
- CI sums up the commits with code and no `Quiz:` trailer nor `Bypass-Quiz` (roadmap, "Then"), so a missing gate shows.
- A setting where every commit of code asks a quiz or a `Bypass-Quiz: <reason>`, for teams that want it.
- README says what holds with a model that does not follow AGENTS.md: the hooks and CI, not the quiz.

Where: `template/cordee/bin/harness/hooks.py`, `brief.py`, the CI files of the template.
