# Roadmap

## Fixes

- [A wrong answer is fixed by ticking another box of the same question](issues/retry-same-question.md).
- [The cockpit's tests read only logs the kit wrote](issues/real-log-excerpts.md).

## Next

1. [Project piloting: module status, issue triage and chained feature plans](changes/project-piloting.md).
2. [Supervision modes: manual, supervised and auto](changes/supervision-modes.md).
3. [Correction routing and convergence toward auto](changes/correction-routing.md).

## Then

- A spoken review: a small optional add-on, outside the kit, that hands a feature's structural changes and `QUIZ.md` to
  a voice client and writes the answers back, so the dev talks a feature through instead of ticking boxes. The core
  stays standard library, with no daemon.
- Shared lessons: a check that several repos adopt from their quiz feedback becomes a pinned component each repo
  pulls through mise.
- Measure the harness: the same tasks with and without Cordee, to keep only what changes the result.
- A relay quiz: the dev who takes over a module answers the quiz of its last batches.
- [Hunks that only change comments count as code in the quiz](issues/comment-only-hunks.md).
- A queue of slow decisions: a reversible one is taken as provisional with a review date, its age shown by `brief`.
- Copilot Chat (the classic VS Code extension) in the cockpit, specified from a team's real logs.
- Someday: publish the exchanges between humans and agents (quiz feedback, hints, trailers) as an open protocol, so
  that a team or a tool can adopt it without the kit.
