---
name: rope
description: Keeps the human roped to each batch of code changes. Use at the start and at the end of every batch that changes files in a git repo, before any commit.
---

# The rope

1. Run `cordee rope <zones>` with the folders you expect to touch (two levels deep, as `src/billing`; a new one with
   a slash, as `src/export/`). It prints the budget, the taut zones, then the human's tags on the last batch
   (step 7). Exit 2: a quiz waits. Stop and ask the human to run `cordee rope answer` in their own terminal, or
   `cordee rope skip`; do nothing else.
2. Intent. If the human's request stands on its own, copy it word for word. After an exchange ("ok, option B"), distill
   one or two lines, in the human's language, and show them before coding. Save it: `cordee rope intent '<intent>'`, a
   quote inside written `'\''` in sh, `''` in PowerShell.
3. Ask only on a structural or irreversible ambiguity: 3 questions at most, each with a default ("without an answer,
   I go with X"), so a plain go is enough.
4. In a taut zone, announce the batch in 2 or 3 lines (questions included) and wait for a go.
5. Run the project's checks during the batch, as usual.
6. Before any commit, run `cordee rope measure`.
   - No output: L0. Go on. Commit locally only if the repo's habits say so. Never push.
   - Exit 3: over budget. Propose a split. If the human keeps the batch, run `cordee rope measure --keep`.
   - "Commit the previous batch first": ask the human to commit it, then measure again.
   - A reviewer brief: L1 or L2. Spawn a fresh reviewer on a smaller model with no conversation history, give it
     `reviewer.md` from this skill's folder, the brief and the language the human writes in. A tool that cannot
     spawn one reviews itself and says so. Then run `cordee rope seal`. On problems, hand them to the reviewer and
     seal again.
7. Tell the human that `QUIZ.md` waits at the repo's root. It is out of git: never open it, never commit it. Never
   show the quiz, its answers or the card in chat. The human answers in the editor then runs `cordee rope check`, or
   runs `cordee rope answer` in their own terminal; never run these for them. The tags they put on the batch there or
   with `cordee rope tag` reach you once, at your next `cordee rope`:
   - retry-batch: fix the working tree with the human's note. Run measure again only if the human asks.
   - tune-harness, with an earlier one of the same kind listed: propose the cheapest durable fix (refactor, test,
     linter rule, then an AGENTS.md line) and the line it makes useless. Make it only on a yes, in a batch of its
     own.
8. The human commits. One batch per fresh session.
