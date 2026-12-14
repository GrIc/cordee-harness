---
governs: [template/cordee/bin/harness/brief.py, template/cordee/bin/harness/discover.py, test/brief]
depends: [checks]
---
# brief

What waits for the dev, read before a batch so that they finish it before producing more, and the step left in a
batch, read from git rather than remembered.

- `brief [<module>]` prints at most three lines of what waits, without fetching: a quiz in another worktree of the
  clone, then the remote branches not merged into `origin/HEAD` (none without it) whose last commit is by another dev,
  not a bot, at least `review-wait-hours` old (4) and less than `abandoned-days` (14), oldest first, with their author:
  [test_brief_shows_quizzes_waiting_in_other_worktrees](/test/brief),
  [test_brief_shows_branches_waiting_for_review_with_their_author](/test/brief),
  [test_brief_says_three_lines_at_most](/test/brief). Both settings come from `cordee/config.yml` at HEAD, and a value
  that is not a whole number stops `brief` with an ERROR that says what to write:
  [test_the_config_sets_how_long_a_branch_waits](/test/brief). Given a module, it says when the dev (the author git
  would write) has no commit yet in its contract or governed paths, and names the three devs who delivered there most.
  It says nothing for a module the dev knows or not committed yet, and never reads a quiz's answers:
  [test_brief_spots_a_dev_s_first_batch_in_a_module](/test/brief),
  [test_brief_is_silent_in_a_known_module](/test/brief).
- `next` prints the one step of COMPILE left, from the state of the batch in git, and always exits 0: with no tracked
  file changed, step 1, to agree with the human on the next change of the roadmap; step 5 while tracked files are
  changed and not staged, or the message is missing or older than the last commit; the audit's findings, drift as step
  3 and the others as step 5; step 6 while a batch that asks a quiz, without `Bypass-Quiz`, has a quiz missing,
  malformed or older than the batch; else step 7, the handoff. It lists the untracked files, which never block:
  [test_next_leads_a_batch_to_its_quiz](/test/brief),
  [test_next_sends_size_to_step_5_and_skips_a_quiz_not_asked](/test/brief). `next` and `brief` both keep `QUIZ.md`
  out of git and write each hook that does not run a command of the kit, as `install-hook` does: they print what they
  wrote, the line to add to a hook they cannot write, or, when `.git` is read-only, that the human runs `install-hook`:
  [test_next_and_brief_install_the_hooks_missing](/test/brief). While `cordee/README.md` at HEAD still holds the
  template's `# <Project>`, `brief` says the first batch is ADOPT, when HEAD tracks code besides what deploy writes
  (`cordee/`, the root's dot files and folders, `opencode.json`, `kilo.jsonc`) and the root's `LICENSE`, `COPYING` or
  `NOTICE`, else GENESIS, and `next` says the same as step 1 when no tracked file changed:
  [test_next_and_brief_lead_to_the_first_batch_until_the_map](/test/brief).
- `discover [<folder>]` sums the tracked files below a folder, the whole repo without one, by the folders it holds,
  the 15 largest: files of code, those a contract governs with their modules, files of prose, and the three most
  common kinds; then the prose in the folder itself. It is where an agent starts in a repo that lived before the
  harness, as [guide/discover.md](../../template/cordee/guide/discover.md) says:
  [test_discover_sums_the_code_by_folder_and_audit_names_code_in_no_module](/test/brief).
- `status` prints, from git and `cordee/`, each module's state (`wip: N batches left`, `done`, `defined`, `to define`
  from `cordee/README.md` and ungoverned folders), open changes in `cordee/changes/` (roadmap order first), and
  unplanned `cordee/issues/*.md` files; `brief` points to `status` at three or more unplanned issues:
  [test_status_shows_modules_roadmap_and_unplanned_issues](/test/brief),
  [test_brief_notes_three_or_more_unplanned_issues](/test/brief).

Constraints: as [checks](checks.md).
