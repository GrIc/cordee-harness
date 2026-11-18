# A weak agent can leave the deploy half done

Seen on 2026-11-18 in the field: Kilo Code (VS Code, "Code" mode) on Gemma 4 26B failed the deploy with repeated
`the question tool was called with invalid arguemnts: ["questions"][0]["questions"]`. The dev switched to "Ask" mode,
which listed the commands left, and ran them by hand. The hook was probably never installed.

Why: the deploy is eight steps the agent carries out (README.md, "Deploy (for agents)"). Step 3 asks for the tool's
question prompt, steps 5 and 6 merge files by hand. Any of them failing leaves a repo that looks deployed and checks
nothing.

Leads:
- `cordee deploy` does the merges of step 5 and the permission files of step 6 itself, and takes the settings of step 3
  as flags (`--tokens`, `--batch-lines`...), asking on the terminal when there is one.
- README gives the human that one command, to run without an agent; the agent's part is to run it, then ADOPT.
- Step 3 asks in plain text, never through the tool's question prompt.
- `deploy` ends with `doctor`, so a half deploy says what is missing.
- `deploy` and `doctor` print a NOTE when they see another method in the repo (`_bmad/`, `.bmad-core/`, skills under
  `.claude/skills/`): AGENTS.md tells the agent to leave it alone, but the human should know it is there.

Where: `README.md` (Deploy), `template/cordee/bin/harness/deploy.py`.
