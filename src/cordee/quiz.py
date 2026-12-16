"""The reviewer's draft, and the quiz and key it is sealed into."""
import hashlib
import os
import re
import urllib.parse
from collections import namedtuple

from cordee import diff
from cordee.model import Form, Outcome

Question = namedtuple("Question", "form title see hint boxes")
Result = namedtuple("Result", "number form outcome hint problem")

LETTERS = "ABC"
HEADING = re.compile(r"## (\d+)\. (\w+): (.+)")
BOX = re.compile(r"- \[([ xX])\] (.+)")
SEALED_HEADING = re.compile(r"## (\d+)\. .+")
SEALED_BOX = re.compile(r"- \[([ xX])\] (?:([ABC])\. (.+)|(I don't know))")
UNTICKED = "no box ticked"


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


def parse_draft(text):
    blocks, problems = [], []
    for line in text.split("\n"):
        if HEADING.fullmatch(line):
            blocks.append((HEADING.fullmatch(line), []))
        elif blocks:
            blocks[-1][1].append(line)
    questions = []
    for number, (heading, lines) in enumerate(blocks, 1):
        see = next((line[4:] for line in lines if line.startswith("See ")), "")
        hint = next((line[5:].strip() for line in lines if line.startswith("Hint:")), "")
        boxes = [BOX.fullmatch(line) for line in lines if BOX.fullmatch(line)]
        where = f"Question {number}:"
        if not see.strip():
            problems.append(f"{where} no See line: cite the intent and the places of the diff.")
        if not hint:
            problems.append(f"{where} no Hint line: say where to look.")
        problems += [f"{where} See {entry} is not an absolute path: copy the path the brief gives."
                     for entry in (e.strip() for e in see.split(", ")) if entry and not os.path.isabs(entry)]
        if len(boxes) != 3:
            problems.append(f"{where} {len(boxes)} boxes, write three.")
        elif [box.group(1) != " " for box in boxes] != [True, False, False]:
            problems.append(f"{where} tick the right answer only, and put it first.")
        questions.append(Question(heading.group(2), heading.group(3), [s.strip() for s in see.split(", ") if s.strip()],
                                  hint, [box.group(2) for box in boxes]))
    return questions, problems


def link(entry, top, base):
    """A Markdown link whose target is relative to base, the folder of quiz.md: the only form both editors follow."""
    path, _, lines = entry.rpartition(":")
    if not (path and re.fullmatch(r"\d+(-\d+)?", lines)):
        path, lines = entry, ""
    try:
        target = os.path.relpath(path, base).replace(os.path.sep, "/")
    except ValueError:
        # On Windows, a repo on another drive than ~/.cordee has no relative path to it.
        target = "file:///" + urllib.parse.quote(path.replace(os.path.sep, "/").lstrip("/"), safe="/:")
    if path.startswith(top + "/"):
        shown = os.path.relpath(path, top).replace(os.path.sep, "/")
    elif not target.startswith(("../", "file:")):
        shown = target
    else:
        shown = path
    if not lines:
        return f"[{shown}]({target})"
    return f"[{shown}:{lines}]({target}#L{lines.partition('-')[0]})"


def seal(questions, top, base, rng):
    batch = diff.batch_id(top)
    stamp = fingerprint(batch)
    out, key = ["# Quiz", "", "Tick one box per question, save, then run cordee rope check.", ""], [stamp]
    for number, question in enumerate(questions, 1):
        order = list(range(len(question.boxes)))
        rng.shuffle(order)
        see = ", ".join(link(entry, top, base) for entry in question.see)
        out += [f"## {number}. {question.title}", f"See {see}", ""]
        out += [f"- [ ] {LETTERS[place]}. {question.boxes[index]}" for place, index in enumerate(order)]
        out += ["- [ ] I don't know", ""]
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
