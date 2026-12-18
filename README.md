# Cordee

Coding agents write code faster than a human can follow it. Cordee keeps the human roped to the agent: after each
batch, before the commit, it asks one question about what the batch does at the level of your intent, and now and
then a dive into one block drawn at random. When you lose track in a part of the code, the agent slows down there:
smaller batches, an announcement before it codes. When you follow, the rope gets slack.

Every measure is computed from git, with no token. Your agent asks the questions in the conversation and grades your
answers against the code. Cordee sends nothing anywhere: its state lives in `~/.cordee/`, and nothing is written in your
repo. The design is in [docs/rope.md](docs/rope.md).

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
`writable_roots = ["/home/<you>/.cordee"]` under `[sandbox_workspace_write]`. Codex also keeps `.git` read-only:
the agent commits there only once you allow it.

Then ask your agent for a change in any git repo. It measures the batch at the end, and when the batch deserves a
question it tells you what was done, then asks. A few words are enough, with your remarks in the same reply: it
tells you what you missed, redoes what you want redone, then commits locally. It never pushes. You have no command to
type. No time for the questions? Say so: the batch goes through, at no cost. If you commit yourself without a word, it
counts as skipped, and the next batch there gets a closer question. `cordee rope review` sums up the last 30 batches.

Cordee is on in every repo. `cordee undeploy` takes it off the repo you are in, or the one whose path you pass: the
rope goes silent there and in its worktrees, and stays on in your other repos. Its journal stays, and the command
prints its folder. `cordee deploy`, or `cordee install` run from the repo, turns it back on.

`cordee uninstall` removes the command and the skill links that install made. It keeps `~/.cordee/`, the journals and
the notes: `cordee uninstall --purge` deletes that folder too, once you answer `y`.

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
