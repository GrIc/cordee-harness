# Zoom cursor: quiz depth follows impact

Why: a senior team deploys Cordee with no quiz, lets its agents deliver, and later wants to give feedback without a
gate. The quiz should go from off, to feedback only, to a gate, one setting at a time. Its depth should follow how much
a batch touches the system, not its line count: close to the code on a sensitive module (authentication, money,
personal data), at the level of behavior and architecture everywhere else. Understanding coverage aims at the floor
plan, not at every nail: the map in `cordee/README.md` (gold), the contracts (silver), the code only where it is
sensitive (bronze). Feedback mode is worth nothing while answers can be guessed, so the answer fix of the roadmap
comes first.
