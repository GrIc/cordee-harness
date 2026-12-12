---
governs: [template/cordee/bin/cockpit, template/cordee/bin/harness/cockpit.py, template/cordee/bin/harness/logs/,
  test/cockpit]
---
# cockpit

The dev's own view of where their agent tokens go, on their machine. It ships with the harness, and an upgrade
replaces it without an agent reading its diff, so that supporting a new tool costs agents nothing. The only thing it
gives away is `usage`, the sums the [ledger](ledger.md) asks for.

- `usage <repo> <since> <until>` sums the tokens spent in a repo over a window by role and exact model
  (`claude-opus-5-5`, as the tool's log names it), with output including reasoning, for each tool below, one reader
  each. Without Python, it says nothing: [test_without_python_only_the_commit_msg_hook_stops](/test/cockpit).
- Claude Code: each reply counts once, a half-written last line, a sub-agent's result and what a tool call's input
  holds are no reply; the session is the writer, a sub-agent whose description names a review or a quiz is the
  reviewer, and `usage` does not read a log not written to since the window started:
  [test_claude_code_splits_writer_and_reviewer_once_per_reply](/test/cockpit). A sub-agent revived in another session
  counts once, even after the repo or its log folder moved:
  [test_claude_code_reads_a_revived_sub_agent_once](/test/cockpit).
- Codex: a log per thread, which opens on the thread's folder, the repo or a folder of it; input without the cache,
  output with its reasoning; a count said again is no new reply, a half-written line and a count without figures
  neither. A thread the dev opened is the writer, a sub-agent whose path or role names a review or a quiz is the
  reviewer, and a log not written to since the window started is not read:
  [test_codex_reads_a_thread_per_log_and_weighs_what_is_sent_along](/test/cockpit).
- opencode, a SQLite base: a session counts when its folder is the repo or a folder of it, whatever the slashes and
  the case of a Windows path; a child session whose title names a review is the reviewer:
  [test_opencode_child_session_is_the_reviewer](/test/cockpit).
- Kilo Code, built on opencode, reads like it from its own base, which its CLI and VS Code extension share:
  [test_kilo_code_reads_like_opencode](/test/cockpit).
- Copilot, its CLI and VS Code's agent host: a log of events per session, which names its repo in any case and with
  either slash; input without the cache, as Anthropic counts it. The session is the writer, a sub-agent whose
  description names a review or a quiz is the reviewer:
  [test_copilot_finds_its_repo_whatever_its_slashes_and_splits_roles](/test/cockpit).
- Antigravity CLI, an index of the conversations by folder, the very repo's, and a transcript each: a session is the
  writer, at the model the dev picked last; a sub-agent takes its role and model from the call that created it, one or
  a list, several in a reply among other tools, the reviewer when its role names a review or a quiz, the session's
  model when the call gives none; a reply without a token count, as before October 2026, or a line still being
  written, is none:
  [test_antigravity_names_the_reviewer_from_the_call_that_spawned_it](/test/cockpit).
- `report <repo> [<since> <until>]`, for the repo holding that folder (`$PWD` may be below its root or go through a
  symlink), over the dev's last 10 agent batches by default, shows Claude Code's and Codex's cost in input-equivalent
  tokens (each provider's price ratios) by role and model, the context a session and a sub-agent start with, the longest
  context and the share of cache reads: all exact. Then, estimated from their size, what is sent along with the calls
  (tool results, skill listing, hooks, MCP instructions, memory files), each written once and read again with every
  later call: [test_report_weighs_roles_and_what_is_sent_along](/test/cockpit),
  [test_report_reads_the_last_ten_batches_by_default](/test/cockpit). For Codex, what is sent along is the tool results,
  the skill listing and `AGENTS.md`: [test_codex_reads_a_thread_per_log_and_weighs_what_is_sent_along](/test/cockpit).
- `hints` prints what the dev's last 10 agent batches show to cut, by batch: MCP servers whose
  instructions are sent but whose tools were never called and that the latest session still lists
  ([test_hints_leave_out_an_mcp_server_the_latest_session_no_longer_lists](/test/cockpit)), plugins never called when
  the skill listing weighs 5% of the cost or more, anything else sent along at 5% or more, a context over 150k tokens:
  [test_hints_name_what_else_is_sent_along_and_a_long_context](/test/cockpit). The window counts batches, not days,
  so that a slow dev and a busy one get the same advice; a teammate's batch is not the dev's, who is the address git
  would write, through the mailmap and in any case:
  [test_hints_find_a_dev_with_a_plus_or_a_mailmap](/test/cockpit). Each hint comes back 10 batches later at the
  earliest, in any worktree of the clone, counted on its own branch; before the first batch or without Python, it
  says nothing:
  [test_hints_say_what_to_cut_once_in_ten_batches](/test/cockpit),
  [test_without_python_only_the_commit_msg_hook_stops](/test/cockpit).
  The batches, the window and when a hint comes back are the [quiz](quiz.md) journal's, which `cordee hints` reads
  first and which runs `cockpit hints` after it when `tokens: true`.
- A format the reader no longer reads gives no wrong figure without a word: `report` notes it and `hints` names it
  when the logs with entries in the window hold no reply it finds, replies without a token count it knows, or replies
  and no skill listing in any log (Claude Code sends one at each session start; a missing `mcp_instructions_delta` or
  `hook_additional_context` says nothing, since no server or hook is a fair reason):
  [test_report_and_hints_say_when_the_format_is_not_read](/test/cockpit).

Constraints: as [checks](checks.md); a new tool is one reader in `harness/logs/`, which `usage` finds by itself,
and `report` and `hints` too when it weighs its calls. Only that reader knows the tool's logs, names and prices.
Tested on Linux, macOS and Windows.
Non-goals: a report for opencode and Kilo Code (only their sums for now), Codex's MCP servers and compactions (none in
the logs read so far), telling apart two batches worked on at the same time, changing the dev's setup (the agent asks,
the dev decides).
