# Developing Cordee 5.0

Cordee 5.0 keeps a developer's way of working with coding agents: the rules (their corrections ripen into checks of
personal packs), the rope (a short quiz on each batch, in the conversation, before the commit) and the bill. Specs:
`docs/cordee-5.md` for the whole, `docs/rope.md` for the rope. Read them before any change. Since decision 148 the
owner no longer uses the rope daily and agents-kit takes over: nothing new is built here. Everything runs on Linux,
macOS and Windows; no new per-agent code (decision 136).

- Python 3.10 or later, standard library only, PEP 8, 120 columns. No dependency, no network, no LLM call.
- Code in `src/cordee/`, entry point `bin/cordee`, tests in `tests/` with `unittest`.
- Nothing is written in the user's repo: state lives under `$CORDEE_HOME` (default `~/.cordee`).
- Tests build their git repos with `tests/helpers.py`, which isolates them from the user's git config and hooks.
  Never write to `~/.git-hooks` or any global git config.
- Run all tests before handing a batch over: `python3 -m unittest discover -s tests -q` prints `OK`.
- Write the test first and watch it fail.
- Comments are rare and say why. Messages say what to do next.
- Decisions about the tool go to `docs/decisions.md`, with a `Rejected:` line.
- Commit a batch locally once the human answered its quiz and nothing is left to redo. Never push or tag: the human
  does.
- 4.x lives on branch `v4`, frozen at 4.3.0. Its code is a source to port from (`git show v4:<path>`), never to
  merge back.
