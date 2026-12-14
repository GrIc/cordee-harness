---
governs: [template/cordee/bin/harness/quiz.py, template/cordee/bin/harness/journal.py,
  template/cordee/bin/harness/learn.py, test/quiz]
depends: [checks]
---
# quiz

The questions that make the human understand an agent batch before it is committed. A fresh reviewer writes them, the
[checks](checks.md)' hook grades them, as the workflow's Quiz section says.

- An agent batch asks one to three questions, none when every changed file is Markdown, `.gitignore`,
  `.gitattributes` or `.gitkeep` that no contract is and no module governs (one written is still graded):
  [test_quiz_passed_adds_the_trailer_and_cleans_up](/test/quiz),
  [test_below_high_risk_a_quiz_asks_one_to_three_questions](/test/quiz),
  [test_wrong_answer_explains_then_a_retry_passes](/test/quiz), [test_a_markdown_only_batch_needs_no_quiz](/test/quiz),
  [test_markdown_and_git_files_need_no_quiz](/test/quiz), [test_a_governed_markdown_batch_asks_a_quiz](/test/quiz).
- A batch that changes or deletes a module declaring `risk: high` asks three or more, and `audit` fails until their
  `See` lines cite every hunk of code, the hook never: [test_a_high_risk_quiz_covers_every_hunk](/test/quiz),
  [test_a_deleted_high_risk_contract_is_high_risk](/test/quiz).
- `key` and `learn --key` write the key with each right letter hashed with the fingerprint and the question's
  number, and grading hashes the ticked box the same way; a key with a letter in clear is refused:
  [test_the_key_seals_its_right_letters](/test/quiz), [test_a_key_with_a_letter_in_clear_is_refused](/test/quiz).
- A wrong answer writes its block once, in the dev's language when the key words it, and the boxes never change the
  grade: [test_a_wrong_answer_writes_a_hint_block_in_the_quiz](/test/quiz),
  [test_a_new_try_keeps_the_feedback_ticked](/test/quiz), [test_feedback_never_changes_the_grade](/test/quiz),
  [test_the_block_speaks_the_key_s_language](/test/quiz). At `quiz: feedback` the block is written and the commit goes
  on, as [checks](checks.md) says: [test_quiz_feedback_never_refuses_and_keeps_the_score_local](/test/run).
- Once the commit of a passed quiz exists, its flagged questions go to the journal, for all the clone's worktrees, and
  the quiz goes: [test_a_passed_quiz_journals_its_flagged_questions](/test/quiz),
  [test_worktrees_share_the_quiz_journal](/test/quiz). So a later commit-msg hook that fails keeps the quiz, a commit
  without the hook leaves none behind, and a clone whose hooks predate this clears it at the next audit or
  fingerprint, even once a merge or a pull put commits on top of the batch:
  [test_a_failing_later_hook_keeps_the_quiz](/test/quiz),
  [test_a_commit_without_the_hook_leaves_no_quiz](/test/quiz), [test_an_amend_clears_its_quiz](/test/quiz),
  [test_audit_clears_the_last_commit_s_quiz](/test/quiz),
  [test_the_next_fingerprint_clears_a_quiz_left_behind](/test/quiz),
  [test_a_merge_on_top_of_the_batch_still_clears_its_quiz](/test/quiz). A quiz left for a batch redone before any
  commit, or rewritten for the same batch, goes there once, when the next `fingerprint` runs:
  [test_a_reworked_batch_journals_the_old_quiz_s_flags](/test/quiz),
  [test_a_quiz_rewritten_for_the_same_batch_journals_its_flags](/test/quiz).
- `cordee hints`, at handoff and whatever `tokens` says, names a module whose answers were flagged unclear or not what
  the dev wanted twice or more over their last 10 agent batches, counted once per question title and cause, then the
  cockpit's hints when `tokens: true`. It asks the agent for a test or a lint rule first, and a line of prose only when
  no check can say it; a check the human accepts is a batch of its own, with `From-Quiz: <module>`, which no check
  reads. A hint comes back 10 batches later at the earliest, once per clone:
  [test_hints_name_a_module_whose_quiz_is_flagged_twice](/test/cockpit),
  [test_hints_find_a_dev_with_a_plus_or_a_mailmap](/test/cockpit). Before the first commit it says nothing:
  [test_before_the_first_commit_touched_says_so_and_the_hints_say_nothing](/test/run).
- `audit` checks its form, so that the reviewer, not the human, meets a malformed quiz:
  [test_audit_checks_the_quiz_before_the_human](/test/quiz), [test_a_see_line_cites_three_places_at_most](/test/quiz).
  A `See` line ignores the blanks around its places and refuses a range that ends before it starts:
  [test_a_see_line_ignores_blanks_and_refuses_an_inverted_range](/test/quiz).
  It only notes a quiz older than its batch: [test_a_quiz_older_than_the_batch_only_warns](/test/quiz). Neither it nor
  `learn --audit` judges where the right boxes are, even the same at every question:
  [test_audit_checks_the_quiz_before_the_human](/test/quiz),
  [test_a_learn_quiz_cites_the_module_at_its_commit](/test/quiz).
- Each question names its level, `code`, `contract` or `map`, and cites what it names. What the batch changes, never
  its size, sets the levels its quiz must ask, as the workflow says: one `code` question for sensitive or high risk
  code, a `contract` one for changed criteria or a module others depend on, a `map` one for a new module, `depends`
  link or row of the map: [test_a_question_names_its_level_and_cites_what_it_names](/test/quiz),
  [test_sensitive_code_asks_a_code_question](/test/quiz), [test_impact_sets_the_levels_the_quiz_asks](/test/quiz),
  [test_a_high_risk_quiz_covers_every_hunk](/test/quiz).
- The trailer counts the questions of each level, and says how many hunks of code the quiz cites, outside what
  `not-code` lists: [test_the_trailer_says_how_much_the_quiz_covers](/test/quiz),
  [test_impact_sets_the_levels_the_quiz_asks](/test/quiz). Code that `.gitattributes` marks binary has its hunks
  too: [test_the_quiz_covers_code_marked_binary](/test/quiz).
- To learn a module no batch changes, `cordee learn <module>` starts a quiz in `LEARN.md` and its own key, beside a
  batch's quiz, and `cordee learn --grade` grades it without a commit, with the same hints and boxes. Once it passes,
  its flags go to the journal on that module and the quiz goes:
  [test_a_learn_quiz_is_graded_without_a_commit](/test/quiz), [test_a_learn_quiz_waits_beside_a_batch_quiz](/test/quiz).
  Its key starts with `learn <module> <commit>`; `learn --audit` checks that each `See` line cites lines that exist at
  that commit, in the files the module governs or the tests its contract links, read from the disk, and once HEAD
  moves both only warn:
  [test_a_learn_quiz_cites_the_module_at_its_commit](/test/quiz), [test_learn_needs_the_module_s_contract](/test/quiz).

Constraints: as [checks](checks.md).
