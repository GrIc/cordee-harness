---
governs: [template/cordee/bin/cordee, template/cordee/bin/harness/__init__.py, template/cordee/bin/harness/__main__.py,
  template/cordee/bin/harness/git.py, template/cordee/bin/harness/drift.py,
  template/cordee/bin/harness/size.py, template/cordee/bin/harness/checks.py, template/cordee/bin/harness/hooks.py,
  template/cordee/bin/harness/doctor.py, template/cordee/bin/harness/deploy.py,
  template/.github/workflows/cordee.yml, template/.gitlab-ci.yml, test/run]
---
# checks

The script a deployed project runs at each commit and in CI: it keeps each contract in step with its code, keeps agent
batches small and asks the [quiz](quiz.md) of an agent batch. It helps, it never locks: every check can be bypassed.

- An agent batch (`Agent-Assisted: yes`, or a co-author address `agent-emails` lists) is refused on drift, on size or on
  a wrong quiz. The human's own commits only get warnings on drift and size, under a line saying that nothing marks the
  commit as an agent's and, if one wrote it, to add `Agent-Assisted: yes` and ask for its quiz:
  [test_agent_drift_blocks](/test/run), [test_an_agent_co_author_marks_an_agent_batch](/test/run),
  [test_human_drift_warns_and_commits](/test/run), [test_over_max_lines_blocks_an_agent_warns_a_human](/test/run). A
  batch whose quiz key holds its fingerprint is an agent batch too, whatever the message says, and the hook adds
  `Agent-Assisted: yes` to it:
  [test_a_quiz_written_for_the_batch_marks_an_agent_batch](/test/run). A `QUIZ.md` with no key at all stops any commit
  that changes files, since only `cordee key` writes one, until the human deletes it:
  [test_a_quiz_without_a_key_stops_the_commit](/test/run). `agent-emails` in `cordee/config.yml` replaces
  the kit's addresses, and a batch that removes one is still judged by its parent's list:
  [test_the_config_lists_the_agent_emails](/test/run).
- `Bypass-Quiz: <reason>` lets an agent batch pass without a quiz, at high risk too, and the trailer stays as the
  trace; drift and size still apply. Without a reason it lifts nothing, and the hook says to write one:
  [test_bypass_quiz_with_a_reason_skips_the_quiz](/test/run), [test_bypass_quiz_holds_at_high_risk](/test/run),
  [test_bypass_quiz_still_checks_drift](/test/run), [test_bypass_quiz_still_checks_size](/test/run),
  [test_bypass_quiz_without_a_reason_asks_the_quiz](/test/run).
- A batch is judged at the highest risk, in the order `none`, `normal`, `high`, of the modules it changes, in the
  parent or in the batch; code outside every module takes the repo's. At `none` an agent batch asks no quiz and
  `cordee next` says to hand off; drift and size still apply: [test_risk_none_asks_no_quiz](/test/run). A batch that
  changes or deletes a file a `sensitive` list of the parent or of the batch matches is judged at `normal` at least:
  [test_a_sensitive_file_always_asks_a_quiz](/test/run).
- `quiz` in `cordee/config.yml` or a contract is `gate` by default, as above. At `feedback` a wrong answer never refuses
  the commit: the hook writes its block, prints its hint and writes `Quiz: feedback, code 3`, never how many were right,
  with the levels as [quiz](quiz.md) counts them. At `off` an agent batch asks no quiz and gets no trailer, and
  `cordee next` says to hand off; drift and size still apply:
  [test_quiz_feedback_never_refuses_and_keeps_the_score_local](/test/run),
  [test_quiz_off_asks_no_quiz_and_still_checks_drift_and_size](/test/run). A batch takes the strictest, in the order
  `off`, `feedback`, `gate`, of the modules it changes, in the parent or in the batch, and the repo's for code in none;
  another value stops every commit: [test_the_strictest_module_s_quiz_wins_over_the_repo_s](/test/run),
  [test_a_quiz_other_than_off_feedback_or_gate_stops_the_commit](/test/run).
- Drift: a commit that changes a module's governed paths changes its contract too, or names the module in
  `Spec-Unchanged(<module>): <reason>`, which also leaves it out of the one-module limit. A `Spec-Unchanged` naming no
  contract, more than one or no reason, or a contract with an empty `governs`, stops every commit:
  [test_spec_unchanged_spares_its_module_only](/test/run),
  [test_spec_unchanged_names_one_module_with_a_reason](/test/run),
  [test_a_spared_module_does_not_count_toward_the_module_limit](/test/run),
  [test_errors_stop_even_a_human_commit](/test/run). A file two contracts govern is the one's whose path holds it
  most closely, so a module inside the folder of another is judged alone, on its own settings; a path both name is in
  both: [test_a_module_inside_another_owns_its_folder](/test/run).
- Size: one module, and `batch-lines` changed lines of code and tests as below, unless `Large-Batch: <reason>`, which
  still notes what it lifts. `batch-lines` comes from `cordee/config.yml`, `MAX_LINES` without it. A batch that changes
  the value is judged on its own, and gets a note saying so; only its own value stops a commit when it is not a number:
  [test_the_config_sets_the_batch_lines_of_the_repo](/test/run). A contract's `batch-lines` replaces it for a batch that
  changes that module's code, higher or lower, under the same rules; SIZE names the file that sets the limit:
  [test_a_contract_sets_the_batch_lines_of_its_module](/test/run). Markdown, `.gitignore`, `.gitattributes`, `.gitkeep`
  and lock files do not count: [test_markdown_git_files_and_lockfiles_do_not_count](/test/run). `not-code` in
  `cordee/config.yml` replaces the lock files, and a batch that widens it is judged by its parent's list:
  [test_the_config_lists_what_is_not_code](/test/run). A rename counts only its edits, and prose renamed to code, or
  back, counts whole: [test_a_rename_counts_only_its_edits](/test/run). Blank lines count for nothing, added or deleted:
  [test_blank_lines_do_not_count](/test/run). A file is binary by its content, a NUL in its first 8000 bytes, never by
  `.gitattributes`: code marked `binary` or `-diff` counts, with a note that says how to read it:
  [test_code_marked_binary_still_counts](/test/run). Over `batch-lines`, a batch gets a note that says it goes on; only
  sensitive code (Markdown aside: it holds the contracts), code of a module at `risk: high`, or code in no module in a
  repo at high risk, makes it SIZE, which names what it changes:
  [test_over_batch_lines_refuses_only_sensitive_or_high_risk_code](/test/run). There, up to 5% over only gets a note:
  [test_over_max_lines_blocks_an_agent_warns_a_human](/test/run), [test_up_to_five_percent_over_only_notes](/test/run),
  [test_two_modules_block_an_agent](/test/run), [test_large_batch_lifts_both_limits](/test/run).
- `install-hook` writes the `commit-msg` and `post-commit` hooks (and, when `tokens: true` in `cordee/config.yml`,
  adds the ledger to `post-commit`, writes `pre-push` and says how to turn the ledger off; when off, it removes its own
  `pre-push` and the core runs even without the cockpit and ledger files), or prints the line to add to a hook it did
  not write; each line passes in a repo without the harness. It adds `/QUIZ.md` to `.git/info/exclude` on a line of
  its own. The `post-commit` hook deletes the proposed message, `.git/cordee/message`, once the commit is made; a commit
  the `commit-msg` hook refuses keeps it: [test_post_commit_removes_the_proposed_message](/test/run),
  [test_install_hook_keeps_the_last_line_of_exclude](/test/run),
  [test_install_hook_respects_an_existing_hook](/test/run),
  [test_install_hook_adds_the_ledger_hooks_that_pass_without_it](/test/run),
  [test_the_line_for_a_shared_hook](/test/run). A `tokens` other than `true` or `false` stops it before it writes a
  hook, as it stops `brief`, `next`, `doctor` and `hints`:
  [test_install_hook_refuses_a_tokens_value_other_than_true_or_false](/test/run).
- `deploy <source> <tag>`, run from the kit's clone, writes the kit's own files (`cordee/bin/`, `cordee/guide/`,
  `cordee/WORKFLOW.md`, `cordee/GETTING-STARTED.md` and `cordee/REFERENCE.md`, deleting what `bin/` and `guide/` no
  longer have), copies the rest of the template that the repo lacks with the CI file of the forge `origin` names,
  never the bytecode a Python left in the kit's clone, updates `<source> <tag>` on the first line of
  `cordee/README.md`, installs the hooks and ends with `doctor`. It lists the other files already in the repo, which the
  agent merges, and stops, touching nothing, when the host of `origin` names neither GitHub nor GitLab and no `--forge`
  says which: [test_deploy_copies_what_is_missing_and_lists_the_rest](/test/run),
  [test_deploy_leaves_out_python_bytecode](/test/run),
  [test_deploy_asks_the_forge_when_origin_names_none](/test/run). Run from a kit inside the repo, the repo's own
  `cordee/bin/` or the kit's `template/` in the kit, it stops before touching anything and says to run it from a clone
  elsewhere: [test_deploy_refuses_a_kit_inside_the_repo](/test/run).
- In the repo's own files, `deploy` updates the block of `AGENTS.md` or adds it at the end, and adds the `CLAUDE.md`
  and `.gitattributes` lines and the `cordee-audit` job of `.gitlab-ci.yml` they lack. It puts the deny rules for
  `git commit`, `git push` and `--no-verify` last in `.claude/settings.json`, created when missing, and in
  `opencode.json`, `kilo.jsonc` and `.vscode/settings.json` when they exist, keeping what was there. It leaves a file
  that is not plain JSON as it is and prints the rules to merge, and run again it adds nothing:
  [test_deploy_merges_its_lines_into_the_repos_files](/test/run).
- `deploy` takes `tokens`, `batch-lines`, `risk`, `review-wait-hours` and `abandoned-days` as options, in any order with
  `--forge`, and writes each on the line of its key in `cordee/config.yml`, commented or not, else at the end; a
  commented line that already shows the value stays. A wrong option or value stops it before it copies anything and
  says what to write. It writes them before it installs the hooks, so `--tokens true` installs the ledger's:
  [test_deploy_writes_the_settings_its_options_give](/test/run). On a first deploy at a terminal, it asks the
  settings no option gave, the scope first, then whether to change the defaults it shows, Enter keeping a default;
  without a terminal, or with a `cordee/config.yml` already there, it asks nothing:
  [test_deploy_asks_the_settings_at_a_terminal_on_a_first_deploy](/test/run).
- `touched` lists the modules a commit changes, in code or contract, each with its changed lines, so that the token
  ledger can split a batch's cost: [test_touched_lists_each_module_with_its_lines](/test/run). Before the first commit,
  it says to commit first, and `cockpit hints` and `cordee hints` say nothing:
  [test_before_the_first_commit_touched_says_so_and_the_hints_say_nothing](/test/run).
- `doctor` prints what a bug report needs: the kit's version, Python, git and the OS, the hooks folder, `tokens: off`
  or, when `tokens: true`, the ledger on or off and the replies each log reader found in 30 days, and an audit's time.
  A NOTE says what to fix: a hook that does not run one of the kit's active commands, `QUIZ.md` not kept out of git, or
  a `cordee/README.md` deployed from another version than the kit's files: [test_doctor_says_what_to_fix](/test/run).
  Another NOTE names the folder of another method, `_bmad/`, `.bmad-core/` or a `.claude/skills/` that holds a skill,
  for the human to keep or remove: [test_doctor_notes_another_method](/test/run).
  The version is raised before each tag: [test_the_version_is_the_last_tag_or_newer](/test/run).
- `quiet <command>` prints one line when the command passes and its last 30 lines when it fails, with its status:
  [test_quiet_hides_a_green_output_and_shows_the_end_of_a_red_one](/test/run). A command missing an argument, or with
  one it does not know, prints the usage: [test_a_command_missing_an_argument_prints_the_usage](/test/run). `hints`
  prints the quiz journal's hints, then the cockpit's when `tokens: true`, as [quiz](quiz.md) says.
- An agent whose sandbox keeps `.git/` read-only sends what the harness keeps there on the standard input:
  `audit --message -` saves the message at `.git/cordee/message` and audits it, `key` writes the quiz's key and
  `learn --key` the key of a module to learn, their right letters hashed as [quiz](quiz.md) says:
  [test_audit_saves_a_message_read_on_its_input](/test/run),
  [test_audit_checks_the_quiz_before_the_human](/test/quiz), [test_a_learn_quiz_is_graded_without_a_commit](/test/quiz).
  With Codex in `workspace-write`, once `bash cordee/bin/cordee` and `git add -A` are approved for good, a batch asks
  no other approval from the first read to the handoff: checked by hand, with Codex.
- CI replays drift and size on each new commit, never the quiz: [test_range_checks_each_commit](/test/run). It then
  sums up the commits that would ask a quiz by their trailers (quizzed, bypassed with a reason, the human's own, an
  agent's with neither) and names those with no quiz, so that a missing gate shows; the sum never fails the job:
  [test_range_sums_up_the_quiz_of_each_commit](/test/run). It skips the commits made before the harness came, not the
  one that removes it: [test_range_ignores_commits_before_adoption](/test/run),
  [test_range_checks_the_commit_that_removes_the_harness](/test/run). On GitLab, those of each push, and for a new
  branch those the default branch lacks: checked by hand on a GitLab project. The hook checks nothing when it finishes
  a merge or a cherry-pick, whose commits were checked when first made:
  [test_a_cherry_pick_asks_no_new_quiz](/test/run); when amending a quizzed commit (`Quiz:` in the message and no
  `QUIZ.md`), it checks drift and size against `HEAD^` and asks no new quiz:
  [test_amending_a_quizzed_commit_checks_against_its_parent](/test/run).
- Guidance starts with `NOTE` and never fails `audit` or a commit: the markdown ratio, which leaves out the kit's
  workflow, guides and block in `AGENTS.md` and the coding style's rows still to settle, and governs paths that match
  nothing: [test_audit_notes_the_markdown_ratio](/test/run), [test_markdown_ratio_leaves_out_the_kit_docs](/test/run),
  [test_audit_points_out_governs_paths_that_match_nothing](/test/run). `audit` names the code a batch changes in no
  module, for its contract to be written first where the intent is not obvious:
  [test_discover_sums_the_code_by_folder_and_audit_names_code_in_no_module](/test/brief). It notes a contract whose
  `depends` changed while `cordee/README.md` did not in the same batch, and says to update the map or to run `cordee
  map`: [test_a_changed_depends_without_the_map_is_noted](/test/contracts).

Constraints: Python 3.10, standard library only, behind a `sh` launcher, and git, on Linux, macOS and Windows (Git
Bash). `audit` of one batch takes under 3 s in a repo of 40 contracts:
[test_audit_takes_under_3_s_with_40_contracts](/test/run). Without Python, `install-hook` and the hook say what to
install, and `--no-verify` still commits: [test_without_python_only_the_commit_msg_hook_stops](/test/cockpit).
Non-goals: locks, an LLM at commit time, drift below the file level, CI for forges other than GitHub and GitLab (they
run the same command). Formats and usage: [WORKFLOW.md](../../template/cordee/WORKFLOW.md). The script's other parts:
[contracts](contracts.md), [quiz](quiz.md), [brief](brief.md).
