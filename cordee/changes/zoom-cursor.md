# Zoom cursor: quiz depth follows impact

Why: a senior team deploys Cordee with no quiz, lets its agents deliver, and later wants to give feedback without a
gate. The quiz should go from off, to feedback only, to a gate, one setting at a time. Its depth should follow how much
a batch touches the system, not its line count: close to the code on a sensitive module (authentication, money,
personal data), at the level of behavior and architecture everywhere else. Understanding coverage aims at the floor
plan, not at every nail: the map in `cordee/README.md` (gold), the contracts (silver), the code only where it is
sensitive (bronze). Feedback mode is worth nothing while answers can be guessed, so the answer fix of the roadmap
comes first.

## Size warns, impact gates (checks)

- Over `batch-lines`, an agent batch gets a note, not a refusal, unless it touches a `sensitive` file or a
  `risk: high` module, where `Large-Batch: <reason>` stays required.
- Records a decision that narrows decision 9, with its `Rejected:` line.

## The map, drawn from the contracts (contracts)

- `cordee map` prints a Mermaid graph of the modules from each contract's `governs` and `depends`, with no LLM call.
- `audit` notes a contract whose `depends` changed while `cordee/README.md` did not.

## Feedback proposes a check before a rule (quiz)

- When `cordee hints` names a module flagged twice, it asks the agent to propose a test or a lint rule first, and a
  line of prose only when no check can say it.
- A check accepted on a *yes* is committed like any batch, with a `From-Quiz: <module>` trailer.
