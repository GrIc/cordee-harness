# Roadmap

## Fixes

- [An agent that ignores AGENTS.md commits as the human](issues/unmarked-agent-commits.md).
- [Nothing points to ADOPT once the deploy session is gone](issues/catch-up-after-deploy.md).
- [A weak agent can leave the deploy half done](issues/deploy-without-agent.md).
- [The ledger finds no opencode session on Windows](issues/opencode-windows-paths.md).
- [Split test/run by module](issues/split-test-run.md).
- [The proposed commit message file persists after commit](issues/clean-message-file.md).
- [Trailing whitespace or inverted spans break the See line check](issues/quiz-see-whitespace.md).
- [The tokens setting in config.yml is never validated](issues/tokens-config-validation.md).
- [Claude Code log reader scans entire history on every commit](issues/claude-logs-mtime.md).
- [The quiz key reveals answers in plain text](issues/hashed-quiz-key.md).
- [Quiz answers follow predictable patterns](issues/random-quiz-answers.md).
- [A wrong answer is fixed by ticking another box of the same question](issues/retry-same-question.md).
- [The format guard does not see a renamed attachment](issues/attachment-format-guard.md).
- [The cockpit's tests read only logs the kit wrote](issues/real-log-excerpts.md).
- [The MCP hint proposes a cut the dev already made](issues/mcp-hint-after-cut.md).

## Next

- [Zoom cursor: quiz depth follows impact](changes/zoom-cursor.md), after the quiz key and answer fixes above.

## Then

- A step back: the agent reads the issues, the changes and the map, and proposes this roadmap as now, next and later,
  each item saying what a user can do once it ships and what it waits on. The human asks for it, or `cordee brief`
  suggests it when issues pile up with no change to carry them.
- A spoken review: a small optional add-on, outside the kit, that hands a batch's decisions and `QUIZ.md` to a voice
  client and writes the answers back, so the dev talks a batch through instead of ticking boxes. The core stays
  standard library, with no daemon.
- Shared lessons: a check that several repos adopt from their quiz feedback becomes a pinned component each repo
  pulls through mise.
- Measure the harness: the same tasks with and without Cordee, to keep only what changes the result.
- CI sums up a merge request from its commits' trailers (quizzed, bypassed with a reason, the human's own, an agent's
  with neither quiz nor reason, as `--no-verify` leaves it), with no quiz of its own.
- A relay quiz: the dev who takes over a module answers the quiz of its last batches.
- [Hunks that only change comments count as code in the quiz](issues/comment-only-hunks.md).
- A queue of slow decisions: a reversible one is taken as provisional with a review date, its age shown by `brief`.
- Copilot Chat (the classic VS Code extension) in the cockpit, specified from a team's real logs.
- Someday: publish the exchanges between humans and agents (quiz feedback, hints, trailers) as an open protocol, so
  that a team or a tool can adopt it without the kit.
