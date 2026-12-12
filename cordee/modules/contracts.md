---
governs: [template/cordee/bin/harness/contracts.py, test/contracts]
depends: [checks]
---
# contracts

How the script reads a contract, written as the workflow's Contracts section says.

- `governs` lists git pathspecs, as a list in brackets that may wrap, as `- path` lines below the key, or as one path;
  the next key and comments are no paths: [test_governs_takes_git_pathspecs](/test/contracts),
  [test_multiline_governs_is_read_fully](/test/contracts),
  [test_governs_reads_a_scalar_or_a_block_list](/test/contracts). An absolute path or one outside the repo stops every
  command that reads it, naming the contract and what to do:
  [test_a_governs_path_outside_the_repo_says_what_to_do](/test/contracts).
- A link in a contract, written as the workflow says, even wrapped over two lines or with an anchor, is drift when the
  commit lacks its file, or when its text is neither found as whole words in that file nor its name or path. Web links
  and links to markdown or to a directory are not checked: [test_a_link_to_a_missing_file_is_drift](/test/contracts),
  [test_a_link_to_a_missing_test_name_is_drift](/test/contracts),
  [test_audit_accepts_links_to_names_groups_and_files](/test/contracts), also in a worktree's hook:
  [test_a_worktree_hook_reads_relative_links](/test/contracts).
- A setting is read from the contract's front matter, else from `cordee/config.yml`, else the kit's default; both hold
  flat `key: value` lines, with quotes and comments allowed. `risk: high` in `cordee/config.yml` puts every module that
  does not say otherwise at high risk, and a contract's `risk: normal` keeps it at normal risk; without the file, the
  harness behaves as before: [test_the_config_sets_the_risk_a_contract_overrides](/test/contracts).
- `risk` takes `none`, `normal` or `high`, in lower case. Another value stops the commit with an ERROR that names its
  file and lists the three; in the base it counts as `normal`, so that the commit fixing it passes:
  [test_a_risk_is_one_of_three_values](/test/contracts).
- `sensitive` takes one entry on the key's line or one per `- ` line below it, never split: a path, a folder ending
  with `/`, or a regular expression between slashes. Unset in `cordee/config.yml`, it is the kit's list; a contract's
  adds to it. A list in brackets other than `[]`, or an expression that does not compile, stops the commit with an
  ERROR that says what to write; in the base it is left out:
  [test_sensitive_takes_files_folders_and_expressions](/test/contracts). The kit's list holds what steers the agents
  too: `AGENTS.md` and `CLAUDE.md` at any depth and in any case, the CI files of GitHub and GitLab and the settings
  where the kit denies commits: [test_the_kit_lists_what_steers_agents](/test/contracts). `agent-emails` and
  `not-code` in `cordee/config.yml` are written and checked the same way, each replacing a list of the kit's when set:
  [test_the_config_lists_the_agent_emails](/test/run), [test_the_config_lists_what_is_not_code](/test/run).
- `cordee map` prints a Mermaid graph of the staged tree's modules, with no LLM call: one node per contract with the
  paths it governs, one arrow per `depends` entry that names a module, both sorted so that two runs print the same
  text. It writes nothing: [test_map_draws_the_modules_from_the_contracts](/test/contracts).
- To learn a module, its contract is read from the file on disk as it stands, committed or not, with the links the
  dev just added: [test_a_learn_quiz_cites_the_module_at_its_commit](/test/quiz).

Constraints: as [checks](checks.md).
