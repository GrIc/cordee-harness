"""The rope's vocabulary. Each member carries what sets it apart, so adding one is adding a line here."""
from enum import Enum


class Word(str, Enum):
    """A member is the word the journal holds, then what its set declares for it."""
    def __new__(cls, word, *_):
        member = str.__new__(cls, word)
        member._value_ = word
        return member

    # Since Python 3.12 an f-string prints Level.L1 without this; StrEnum needs 3.11.
    __str__ = str.__str__


class Kind(Word):
    """What a line of the journal records."""
    START = "start"
    BATCH = "batch"
    ANSWER = "answer"
    TAG = "tag"
    SKIP = "skip"


class Form(Word):
    """A question on the whole batch (high) or on one hunk of it (dive)."""
    HIGH = "high"
    DIVE = "dive"


class Outcome(Word):
    """How a question was answered. says: the words the human reads."""
    RIGHT = "right", "right"
    WRONG = "wrong", "wrong"
    IDK = "idk", "I don't know"

    def __init__(self, _, says):
        self.says = says


class Level(Word):
    """How much a batch deserves to be asked. questions: how many, before the one a kept batch adds."""
    L0 = "L0", 0
    L1 = "L1", 1
    L2 = "L2", 2

    def __init__(self, _, questions):
        self.questions = questions


class Tag(Word):
    """What the human says of a graded batch.
    cancels: the batch's misses do not count. recalls: the earlier ones of the same zones are shown again.
    advice: what the agent does with it, none when the tag is not for the agent."""
    RETRY_BATCH = ("retry-batch", True, False,
                   "Fix the working tree; run cordee rope measure again only if the human asks.")
    TUNE_HARNESS = ("tune-harness", False, True,
                    "Same kind again? Propose a refactor, a test, a linter rule, then an AGENTS.md line, "
                    "and the line it makes useless.")
    UNCLEAR_QUESTION = "unclear-question", True, False, None

    def __init__(self, _, cancels, recalls, advice):
        self.cancels, self.recalls, self.advice = cancels, recalls, advice


class Tension(Word):
    """From the loosest to the strictest. caveat: what the human reads after "is now <tension>"."""
    SLACK = "slack", 4, 1, ""
    NORMAL = "normal", 2, 1, ""
    # The human tags after reading this line, and those tags cancel the miss that made the zone taut.
    TAUT = "taut", 1, 0, f", unless you tag the batch {' or '.join(tag for tag in Tag if tag.cancels)}"

    def __init__(self, _, max_zones, max_unfamiliar, caveat):
        self.max_zones, self.max_unfamiliar, self.caveat = max_zones, max_unfamiliar, caveat

    @classmethod
    def first(cls, familiar):
        """Where a zone starts, by whether the human ever committed there."""
        return cls.NORMAL if familiar else cls.TAUT

    @classmethod
    def strictest(cls, tensions):
        """The one that sets the budget when a batch touches several zones."""
        return max(tensions, key=list(cls).index)

    @property
    def looser(self):
        """One step down, slack staying slack."""
        steps = list(Tension)
        return steps[max(0, steps.index(self) - 1)]

    def graded(self, right, run):
        """The tension and the run of right high answers, once one more is graded."""
        if not right:
            return Tension.TAUT, 0
        loosens = run == 2 and self.looser is not self
        return (self.looser, 0) if loosens else (self, run + 1)
