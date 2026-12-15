"""The reviewer's draft, and the quiz and key it is sealed into."""
import hashlib
import os
import re
from collections import namedtuple

from cordee import diff

Question = namedtuple("Question", "form title see hint boxes")

LETTERS = "ABC"
HEADING = re.compile(r"## (\d+)\. (\w+): (.+)")
BOX = re.compile(r"- \[([ xX])\] (.+)")


def fingerprint(batch):
    """The hash git gives the batch id as a blob, worked out here."""
    text = batch.encode()
    return hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest()


def hash_letter(fingerprint, number, letter):
    """What the key holds for a question's right letter: a cat of the key does not show the letter."""
    return hashlib.sha256(f"{fingerprint} {number} {letter}".encode()).hexdigest()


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
        problems += [f"{where} See {entry} is not an absolute path: write /abs/path:line."
                     for entry in (e.strip() for e in see.split(", ")) if entry and not entry.startswith("/")]
        if len(boxes) != 3:
            problems.append(f"{where} {len(boxes)} boxes, write three.")
        elif [box.group(1) != " " for box in boxes] != [True, False, False]:
            problems.append(f"{where} tick the right answer only, and put it first.")
        questions.append(Question(heading.group(2), heading.group(3), [s.strip() for s in see.split(", ") if s.strip()],
                                  hint, [box.group(2) for box in boxes]))
    return questions, problems


def link(entry, top):
    path, _, lines = entry.rpartition(":")
    if not (path and re.fullmatch(r"\d+(-\d+)?", lines)):
        path, lines = entry, ""
    shown = os.path.relpath(path, top) if path.startswith(top + "/") else path
    if not lines:
        return f"[{shown}]({path})"
    first, _, last = lines.partition("-")
    anchor = f"#L{first}" + (f"-L{last}" if last else "")
    return f"[{shown}:{lines}]({path}{anchor})"


def seal(questions, top, rng):
    batch = diff.batch_id(top)
    stamp = fingerprint(batch)
    out, key = ["# Quiz", "", "Tick one box per question, then run cordee rope check.", ""], [stamp]
    for number, question in enumerate(questions, 1):
        order = list(range(len(question.boxes)))
        rng.shuffle(order)
        out += [f"## {number}. {question.title}", "See " + ", ".join(link(entry, top) for entry in question.see), ""]
        out += [f"- [ ] {LETTERS[place]}. {question.boxes[index]}" for place, index in enumerate(order)]
        out += ["- [ ] I don't know", ""]
        key.append(f"{hash_letter(stamp, number, LETTERS[order.index(0)])} {question.hint}")
    return "\n".join(out), key
