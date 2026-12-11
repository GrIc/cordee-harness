# Zoom cursor: quiz depth follows impact

Why: a senior team deploys Cordee with no quiz, lets its agents deliver, and later wants to give feedback without a
gate. The quiz should go from off, to feedback only, to a gate, one setting at a time. Its depth should follow how much
a batch touches the system, not its line count: close to the code on a sensitive module (authentication, money,
personal data), at the level of behavior and architecture everywhere else. Understanding coverage aims at the floor
plan, not at every nail: the map in `cordee/README.md` (gold), the contracts (silver), the code only where it is
sensitive (bronze). Feedback mode is worth nothing while answers can be guessed, so
[hashed-quiz-key](../issues/hashed-quiz-key.md) and [random-quiz-answers](../issues/random-quiz-answers.md) come first.

## A quiz setting with three levels (checks)

- `quiz: off | feedback | gate` in `cordee/config.yml` and a contract's front matter, `gate` by default, as today.
- `off`: no `QUIZ.md` is asked of an agent batch; drift and size still run.
- `feedback`: the reviewer writes `QUIZ.md`; a wrong answer writes its hint and its boxes but never refuses the commit,
  and the trailer says `Quiz: feedback 1/3`.
- A module's `quiz` overrides the repo's, so a sensitive module can stay `gate` in a repo set to `off`.

## Impact sets the zoom (quiz)

- Each question names its level: `code` (cites hunks), `contract` (cites a criterion), or `map` (cites the map).
- A batch touching a `sensitive` file or a `risk: high` module asks at least one `code` question on that file.
- A batch changing a contract's criteria, or a module that another module `depends` on, asks a `contract` question.
- A batch that adds a module, a `depends` link or a row of the map asks a `map` question.
- Otherwise one `contract` or `map` question is enough, whatever the line count.
- The trailer counts the levels: `Quiz: 3/3, code 1 contract 1 map 1, covers 2/7`.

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
