---
name: rope
description: Keeps the human roped to each batch of code changes. Use at the start and at the end of every batch that changes files in a git repo, before any commit.
---

# The rope

You run every command; the human types none. Write to them in their language.

1. Run `cordee rope <zones>` with the folders you expect to touch (two levels deep, as `src/billing`; a new one with
   a slash, as `src/export/`). Plan within the budget it prints.
2. Intent: the human's request if it stands on its own. After an exchange ("ok, option B"), distill one or two lines
   and show them before coding.
3. Ask only on a structural or irreversible ambiguity: 3 questions at most, each with a default ("without an answer,
   I go with X"). In a taut zone, announce the batch in 2 or 3 lines, questions included, and wait for a go.
4. Run the project's checks during the batch, as usual. Before any commit, run `cordee rope measure`.
   - No output: L0. Go on, and commit locally only if the repo's habits say so.
   - Exit 3: over budget. Propose a split. If the human keeps the batch, run `cordee rope measure --keep`.
   - "Commit the previous batch first": commit that one apart from this one, then measure again.
5. On questions, explain first, then ask and wait. Never answer for the human.
   - Brief + lone decisions upfront (never hide a lone decision to trap them). Adapt depth to tension:
     - `Mode: guided` (taut/unfamiliar): visual + 2-3 named steps + 1 concrete input->output trace.
     - `normal`: brief + compact visual (flow or Before/After table). `slack`: 2 lines, visual only if helpful.
     Use the richest visual the UI renders: Mermaid (or SVG/artifact when supported and helpful) in web/desktop/IDE,
     compact ASCII or Before/After table in a terminal.
   - High question: one idea (why, consequence or trade-off of the explained flow), answerable without file hunting.
   - Dive questions: paste or summarize each drawn block and its caller right in chat, then ask one simple question
     (concrete prediction in guided mode, role/guardrail otherwise). Never syntax, regex, or double questions.
   - Zone line from `measure`, and invite remarks. "I don't know" is an answer.
6. Grade against the code: quote lines, name misses, no flattery. Right means the point is there. Explain any gap with
   the intent; redo what they ask. If a wrong answer exposes a mismatch on a lone decision, confirm before committing.
7. Run `cordee rope record <right|wrong|idk per question> [tags] [-- their words]`. Tag only what they said, and tell
   them which. Late tags go alone: `cordee rope record <tag> -- <words>`.
   - retry-batch: wrong or not wanted. unclear-question: bad question or contested grade.
   - tune-harness: harness should have prevented it. With an earlier one of the same kind, propose the cheapest durable
     fix (refactor, test, linter, then AGENTS.md) and the line it makes useless; apply only on a yes, in its own batch.
8. Once answered and nothing is left to redo or confirm, commit locally without asking again (unless the repo says
   otherwise). Never push. If they move on without answering, do not insist. One batch per fresh session.
