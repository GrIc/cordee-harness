# Developing Cordee 5.0

Cordee 5.0 is the rope: a zero-token loop that quizzes the human on each agent batch before the commit, and slows the
agent down in a zone when the human loses track. Spec: `docs/rope.md`. Read it before any change.

- Python 3.10 or later, standard library only, PEP 8, 120 columns. No dependency, no network, no LLM call.
- Code in `src/cordee/`, entry point `bin/cordee`, tests in `tests/` with `unittest`.
- Nothing is ever written in the user's repo: state lives under `$CORDEE_HOME` (default `~/.cordee`).
- Tests build their git repos with `tests/helpers.py`, which isolates them from the user's git config and hooks.
  Never write to `~/.git-hooks` or any global git config.
- Run all tests before handing a batch over: `python3 -m unittest discover -s tests -q` prints `OK`.
- Write the test first and watch it fail.
- Comments are rare and say why. Messages say what to do next.
- Decisions about the tool go to `docs/decisions.md`, with a `Rejected:` line.
- Never commit, push or tag: the human does.
- 4.x lives on branch `v4`, frozen at 4.3.0. Its code is a source to port from (`git show v4:<path>`), never to
  merge back.
