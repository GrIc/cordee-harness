"""The reviewer's draft, and the quiz and key it is sealed into."""
import hashlib
import re
import textwrap
from collections import namedtuple

from cordee import diff
from cordee.model import Form, Outcome

Question = namedtuple("Question", "form title see hint boxes unsure")
Result = namedtuple("Result", "number form outcome hint problem")

LETTERS = "ABC"
HEADING = re.compile(r"## (\d+)\. (\w+): (.+)")
BOX = re.compile(r"- \[([ xX])\] (.+)")
SEALED_HEADING = re.compile(r"## (\d+)\. .+")
# The box without a letter is "I don't know", in the human's language.
SEALED_BOX = re.compile(r"- \[([ xX])\] (?:([ABC])\. (.+)|(.+))")
UNTICKED = "no box ticked"
INSTRUCTION = ("Tick one box per question, save, then run `cordee rope check`. "
               "Or answer in your terminal: `cordee rope answer`.")


def fingerprint(batch):
    """The hash git gives the batch id as a blob, worked out here."""
    text = batch.encode()
    return hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest()


def hash_letter(fingerprint, number, letter):
    """What the key holds for a question's right letter: a cat of the key does not show the letter."""
    return hashlib.sha256(f"{fingerprint} {number} {letter}".encode()).hexdigest()


def form_of(number):
    return Form.HIGH if number == 1 else Form.DIVE


def box_hash(texts):
    return hashlib.sha256("\n".join(texts).encode()).hexdigest()


def parse_draft(text, top):
    """The opening, the questions, and what the reviewer has to fix."""
    opening, blocks, problems = [], [], []
    for line in text.split("\n"):
        if HEADING.fullmatch(line):
            blocks.append((HEADING.fullmatch(line), []))
        else:
            (blocks[-1][1] if blocks else opening).append(line)
    opening = "\n".join(opening).strip()
    if "cordee rope check" not in opening:
        problems.append("No opening: before question 1, say what was done, then the two lines of the brief.")
    questions = []
    for number, (heading, lines) in enumerate(blocks, 1):
        see = next((line[4:] for line in lines if line.startswith("See ")), "")
        hint = next((line[5:].strip() for line in lines if line.startswith("Hint:")), "")
        boxes = [BOX.fullmatch(line) for line in lines if BOX.fullmatch(line)]
        where = f"Question {number}:"
        if not see.strip():
            problems.append(f"{where} no See line: cite the places of the diff.")
        if not hint:
            problems.append(f"{where} no Hint line: say where to look.")
        places = [entry.strip() for entry in see.split(", ") if entry.strip()]
        problems += [f"{where} See {entry} is not under {top}: write the whole path."
                     for entry in places if not entry.startswith(top + "/")]
        if len(boxes) != 4:
            problems.append(f"{where} {len(boxes)} boxes, write three answers, then \"I don't know\".")
        elif [box.group(1) != " " for box in boxes] != [True, False, False, False]:
            problems.append(f"{where} tick the right answer only, and put it first.")
        *answers, unsure = [box.group(2) for box in boxes] or [""]
        questions.append(Question(heading.group(2), heading.group(3), places, hint, answers, unsure))
    return opening, questions, problems


def link(entry, top):
    """A Markdown link relative to the repo's root, where the quiz is: the only form VS Code and IntelliJ both
    follow."""
    shown = entry.removeprefix(top + "/")
    path, _, lines = shown.rpartition(":")
    if not re.fullmatch(r"\d+(-\d+)?", lines):
        return f"[{shown}]({shown})"
    return f"[{shown}]({path}#L{lines.partition('-')[0]})"


def seal(intent, opening, questions, top, rng):
    batch = diff.batch_id(top)
    stamp = fingerprint(batch)
    out, key = [textwrap.indent(intent.strip(), "> ", lambda line: True), "", opening, ""], [stamp]
    for number, question in enumerate(questions, 1):
        order = list(range(len(question.boxes)))
        rng.shuffle(order)
        out += [f"## {number}. {question.title}", ", ".join(link(entry, top) for entry in question.see), ""]
        out += [f"- [ ] {LETTERS[place]}. {question.boxes[index]}" for place, index in enumerate(order)]
        out += [f"- [ ] {question.unsure}", ""]
        shown = [question.boxes[index] for index in order]
        key.append(f"{hash_letter(stamp, number, LETTERS[order.index(0)])} {box_hash(shown)} {question.hint}")
    return "\n".join(out), key


def _answer(number, block, stamp, letter_hash, boxes):
    """One question's outcome and, when it has none, what is wrong with the quiz."""
    sealed, ticked = [], []
    for line in block:
        found = SEALED_BOX.fullmatch(line)
        if found:
            sealed.append(found)
            if found.group(1) != " ":
                ticked.append(found)
    texts = [found.group(3) for found in sealed if found.group(2)]
    if [found.group(2) for found in sealed] != [*LETTERS, None]:
        return Outcome.WRONG, "the question was damaged"
    if box_hash(texts) != boxes:
        return Outcome.WRONG, "a box text was changed"
    if not ticked:
        return Outcome.WRONG, UNTICKED
    if len(ticked) > 1:
        return Outcome.WRONG, f"{len(ticked)} boxes ticked"
    if ticked[0].group(4):
        return Outcome.IDK, ""
    right = hash_letter(stamp, number, ticked[0].group(2)) == letter_hash
    return (Outcome.RIGHT if right else Outcome.WRONG), ""


def grade(quiz_md, key):
    stamp = key[0]
    blocks = {}
    current = None
    for line in quiz_md.splitlines():
        heading = SEALED_HEADING.fullmatch(line)
        if heading:
            current = blocks.setdefault(int(heading.group(1)), [])
        elif current is not None:
            current.append(line)
    results = []
    for number, entry in enumerate(key[1:], 1):
        letter_hash, boxes, hint = entry.split(" ", 2)
        outcome, problem = _answer(number, blocks.get(number, []), stamp, letter_hash, boxes)
        results.append(Result(number, form_of(number), outcome, hint, problem))
    return results
