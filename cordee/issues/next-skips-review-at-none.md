# next skips the review at risk none, without saying why

Seen on 2026-12-11 in atlas (`risk: none` in `cordee/config.yml`), on a batch of code in a module without its own
`risk`: once the message was written, `cordee next` went from step 5 to "step 7: hand off, then the human commits". The
agent took it for a bug of the harness, spawned a reviewer anyway, and the reviewer wrote a quiz nobody asked for.

Why: `brief.step_left` returns step 7 when `batch.level == "none"` and no `QUIZ.md` exists. WORKFLOW waives the quiz at
`none`, not the review: step 6 asks a fresh reviewer for findings first, then a quiz. So `next` skips a review the
workflow still asks for, and its line gives no reason, so the agent cannot tell a waived step from a broken one.

Leads:
- At `none`, return a step 6 that asks for the review only: "step 6: a fresh reviewer reads the staged diff and reports
  its findings; at risk none, no quiz." Or, if the review is meant to be optional at `none`, say it in WORKFLOW.
- Either way, give the reason in the step 7 line ("risk none: no quiz").

Where: `template/cordee/bin/harness/brief.py` (`step_left`), `template/cordee/WORKFLOW.md` (COMPILE step 6, Quiz).
