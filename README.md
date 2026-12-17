# Cordee

Coding agents write code faster than a human can follow it. Cordee keeps the human roped to the agent: after each
batch, before the commit, it asks one question about what the batch does at the level of your intent, and now and
then a dive into one line drawn at random. When you lose track in a part of the code, the agent slows down there:
smaller batches, an announcement before it codes. When you follow, the rope gets slack.

Every measure is computed from git, with no token. The questions come from a fresh reviewer agent that never saw the
author's conversation. Nothing about you leaves your machine: state lives in `~/.cordee/`. The only file written in
your repo is `QUIZ.md`, kept out of git, while a quiz waits for you. The design is in [docs/rope.md](docs/rope.md).

Status: 5.0 is in its first trial. The rope runs; next come the rules: your corrections ripen into checks of
versioned packs, one per stack, that follow you from repo to repo. The whole of 5.0 is in [docs/cordee-5.md](docs/cordee-5.md).

## Install

Clone this repository, then run `bin/cordee install`. It links `cordee` into `~/.local/bin` and the `rope` skill into
the skill folders of the agents it finds: `~/.claude/skills` for Claude Code, `~/.agents/skills` for Codex, opencode
and Cursor, `~/.copilot/skills` for GitHub Copilot (CLI and VS Code), `~/.gemini/config/skills` for the Antigravity CLI
(`agy`). Nothing is copied: a `git pull` in the clone updates both. Python 3.10 or later and git are all it needs.

On Windows, run `py -3 bin\cordee install` from the clone. It writes `cordee.cmd` (PowerShell, cmd) and a `cordee` for
Git Bash into `%USERPROFILE%\.local\bin`, and makes junctions for the skill, which need no admin right. Add that
folder to your user PATH, then restart your editor so its terminals see it.

An agent that runs its commands in a sandbox (Codex, or Claude Code with its sandbox on) needs `~/.cordee` as a
writable folder. Create it (`mkdir -p ~/.cordee`), then give its absolute path: in `~/.claude/settings.json`,
`"permissions": {"additionalDirectories": ["/home/<you>/.cordee"]}`; in `~/.codex/config.toml`,
`writable_roots = ["/home/<you>/.cordee"]` under `[sandbox_workspace_write]`. Codex also keeps `.git` read-only: add
the line `/QUIZ.md` to `.git/info/exclude` yourself, once per clone.

Then ask your agent for a change in any git repo. It states the intent, measures the batch at the end, and when the
batch deserves a question a fresh reviewer writes `QUIZ.md` at the root of the repo and opens it. It is in your
language, and tells what was done before it asks. Answer in the editor, save, and run `cordee rope check`, or run
`cordee rope answer` in your own terminal. `cordee rope review` sums up the last 30 batches.

A repo on Cordee 4.x stays on the `v4.3.0` tag: 5.0 is not an upgrade path. 4.x lives on the `v4` branch.

## Settings

Each repo has its state in `~/.cordee/workspaces/<repo>-<hash>/`. An optional `config.yml` there sets:

```yaml
zone-depth: 3        # folders that make a zone, 2 by default (src/billing)
sensitive:           # files that always deserve a question, besides the agents', CI and IDE files
  - src/payments/
docs:                # files read as docs, besides *.md, *.rst, *.txt and docs/
  - notes/
  - /\.adoc$/
```

A list entry is a file, a folder ending with `/` for everything under it, or a regular expression between slashes.
