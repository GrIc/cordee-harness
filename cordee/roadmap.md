# Roadmap

4.x is frozen at 4.3.0: nothing below will be built on this line. The open issues stay as known limits:

- [A wrong answer is fixed by ticking another box of the same question](issues/retry-same-question.md).
- [The cockpit's tests read only logs the kit wrote](issues/real-log-excerpts.md).
- [`cordee next` skips the review at risk none, without saying why](issues/next-skips-review-at-none.md).
- [Hunks that only change comments count as code in the quiz](issues/comment-only-hunks.md).

The zoom cursor shipped in 4.3.0. What was planned next:

- A step back: the agent reads the issues, the changes and the map, and proposes this roadmap as now, next and later,
  each item saying what a user can do once it ships and what it waits on. The human asks for it, or `cordee brief`
  suggests it when issues pile up with no change to carry them.
- A spoken review: a small optional add-on, outside the kit, that hands a batch's decisions and `QUIZ.md` to a voice
  client and writes the answers back, so the dev talks a batch through instead of ticking boxes. The core stays
  standard library, with no daemon.
- Shared lessons: a check that several repos adopt from their quiz feedback becomes a pinned component each repo
  pulls through mise.
- Measure the harness: the same tasks with and without Cordee, to keep only what changes the result.
- A relay quiz: the dev who takes over a module answers the quiz of its last batches.
- A queue of slow decisions: a reversible one is taken as provisional with a review date, its age shown by `brief`.
- Copilot Chat (the classic VS Code extension) in the cockpit, specified from a team's real logs.
- Someday: publish the exchanges between humans and agents (quiz feedback, hints, trailers) as an open protocol, so
  that a team or a tool can adopt it without the kit.
