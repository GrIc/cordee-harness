# Correction routing and convergence toward auto

Why: today `cordee hints` only proposes a rule after a module is flagged twice over 10 batches, and `quiz: feedback`
deleted `QUIZ.md` without recording anything. To actually thicken the environment and earn `mode: auto` over time, every
human correction on a quiz (in `manual` as in `supervised`) must route immediately before closing the batch or feature,
and the harness must track which kinds of decisions keep getting confirmed so questions per feature fall toward zero.

User scenarios:
- During a `manual` batch quiz or a `supervised` end-of-feature quiz, the human answers wrong or flags a gap / unwanted
  behavior: before the feature closes, the agent routes that feedback into one of three outcomes - a mechanical
  **check** (test or lint rule, preferred), a targeted **note** (contract criterion or ADR when no check can express
  it), or **drop** (one-off).
- The check or note is applied before the feature closes, so the same gap cannot recur on the next feature.
- Across features, the harness tracks decision categories locally: categories confirmed repeatedly stop being asked
  (with periodic spot-checks), while any human correction immediately reopens that category. Questions per feature trend
  downward, giving objective evidence of readiness for `mode: auto`.

## Route every human correction before closing the feature (quiz)

- Any wrong answer or human flag (`not-understood`, `unclear`, `not-wanted`, or free comment) in `manual` or
  `supervised` triggers an immediate routing step before the batch or feature closes, instead of waiting for two
  occurrences across 10 batches.
- The routing classifies each correction into `check` (test or lint rule, first choice), `note` (contract, ADR, or
  coding style only when no check fits), or `drop` (one-off), and records the outcome in the local quiz journal.
- `cordee hints` surfaces unrouted corrections and keeps the `From-Quiz: <module>` trail for checks added from quiz
  feedback.

## Ask less over time and reopen on correction (quiz)

- The local quiz journal records confirmed vs corrected question categories (by module and level: `map`, `contract`,
  `code`) without ever pushing personal scores to git.
- Once a category is repeatedly confirmed without corrections, reviewer guidance skips asking about it by default (with
  periodic spot-checks) and immediately reopens it if a correction occurs.

## Surface convergence trend in status and brief (brief)

- `cordee status` and `cordee brief` show the local convergence trend (questions per feature falling over time) from
  the quiz journal, helping a team decide when a repo or module is ready for `mode: auto`.
