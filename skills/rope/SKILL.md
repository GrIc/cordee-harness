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
   - Brief, your lone decisions upfront (never hidden to trap them). `Mode: guided`: a visual, 2-3 named steps and one
     input->output trace. `normal`: a compact visual. `slack`: 2 lines. Use the richest visual the UI renders: Mermaid
     (or SVG/artifact) in web/desktop/IDE, compact ASCII or a Before/After table in a terminal.
   - Each question is one common situation of use, no edge case: what the module does there. Name the one aspect asked:
     a few words answer it, yes/no or richer. Too subtle: multiple choice, 3 believable options, no hint. Drop it if
     git or the language is enough to answer, or if a wrong answer would not make them misuse or break the module.
     Never your reasons for a detail, never two questions in one. The high question is on the whole flow.
   - Dive: show each drawn block and its caller in chat. If it is plumbing, climb to the first caller that decides
     something, say so, and ask there. End with `measure`'s zone line, and invite remarks, "I don't know" included.
6. Grade against the code: quote lines, name misses, no flattery. Right: the aspect asked is there; tell the rest, not
   as a miss. Code off their intent is its gap, not their miss: right; redo what they ask. Lone decision missed: ask.
   - On "I don't know" or a miss, offer a lesson. On a yes, teach in plain words with one example, ask if it is clear,
     then check with a new situation: right there is recorded `right`. On a no, record the first answer.
7. Run `cordee rope record <right|wrong|idk per question> [tags] [-- their words]`. Tag only what they said; say which.
   Late tags go alone (`cordee rope record <tag> -- <words>`). retry-batch: wrong or not wanted. unclear-question: bad
   question, contested grade. tune-harness: the harness should prevent it; if it comes back, propose a refactor, test,
   linter or AGENTS.md line, in that order, and the line it makes useless, only on a yes, in its own batch.
8. Once answered and nothing is left to redo or confirm, commit locally without asking again (unless the repo says
   otherwise). Never push. If they move on without answering, do not insist. One batch per fresh session.
