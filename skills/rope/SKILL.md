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
5. On questions, write the quiz in the conversation, then stop and wait. Never answer for the human.
   - What the batch does, in 2 or 3 lines, without what would give an answer away: limit cases, your lone decisions.
   - The high question: their intent against what the diff really does, where the two drift apart most. What happens
     when <situation>, what changes outside <target>, or what you chose where the intent was silent.
   - One question per place drawn, on the whole block around it (name it, with its lines): its role, what it protects,
     a side effect. Never on syntax or a regular expression.
   - The zone line `measure` printed, and an invitation to add remarks. "I don't know" is an answer.
6. Grade against the code: quote the lines, name what the answer missed, no flattery. Right means the point is there.
   Then your lone decisions, the gap with the intent, and a Mermaid diagram only if words are not enough. Redo what
   they asked to redo.
7. Run `cordee rope record <right|wrong|idk per question> [tags] [-- their words]`. Tag only what they said, and tell
   them which. A tag that comes later goes alone: `cordee rope record <tag> -- <words>`.
   - retry-batch: you did it wrong, or not what they wanted. unclear-question: they contest a question or its grade.
   - tune-harness: the harness should have prevented it. With an earlier one of the same kind listed, propose the
     cheapest durable fix (refactor, test, linter rule, then an AGENTS.md line) and the line it makes useless. Make it
     only on a yes, in a batch of its own.
8. Once they answered and nothing is left to redo, commit locally without asking again, unless the repo says
   otherwise. Never push. If they move on without answering, do not insist. One batch per fresh session.
