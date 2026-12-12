"""The quiz: its form, its grade, the block under a wrong answer, and how much of the batch it covers."""
import hashlib
import os
import re
import sys
from types import SimpleNamespace

from harness.git import commit_or, git, lines

QUIZ = "QUIZ.md"
# How close to the code a question asks, the first word of its See line, and what it cites.
LEVELS = {"code": "a file of the batch other than a contract or the map", "contract": "a contract",
          "map": "cordee/README.md, cordee/architecture.md or a contract"}
MAPS = ("cordee/README.md", "cordee/architecture.md")

# The block's words when the key does not give them in the dev's language.
WORDS = ["Wrong.", "Hint:", "Type *quiz feedback* to your agent to talk it through.",
         "Optional, why? (stays on this machine)", "I had not understood the code", "The question is unclear",
         "The code does not do what I wanted", "Other:"]


def grade(batch):
    """Checks the boxes ticked in QUIZ.md against the reviewer's key, and writes a block under each wrong answer."""
    if not os.path.isfile(QUIZ):
        sys.exit("No quiz for this agent-assisted batch: ask the fresh reviewer for QUIZ.md (see cordee/WORKFLOW.md).")
    form(batch)
    answers(batch.questions, QUIZ, key_path(), "commit again")


def answers(found, quiz, key, again):
    """Exits unless each question found is right, once a block is written under each wrong one. again says what the dev
    does once the answers are fixed."""
    wrong = {}
    for question in found:
        if question.ticks != 1:
            sys.exit(f"Tick exactly one box for question {question.number} in {quiz}, save, then {again}.")
        if question.pick != question.right:
            wrong[question.number] = question.hint
            print(f"Question {question.number} is wrong: a hint is in {quiz}.", file=sys.stderr)
    if wrong:
        feedback(wrong, len(found), quiz, key)
        sys.exit(f"{len(found) - len(wrong)}/{len(found)}. Fix your answers in {quiz}, save, then {again}.")


def form(batch):
    """The reviewer's part: QUIZ.md and its key fit the staged batch. Notes in batch its questions and its
    coverage. Needs batch.changed, batch.level, batch.citable and batch.asks, set by the checks."""
    key = key_path()
    if not os.path.isfile(key):
        sys.exit("QUIZ.md has no key: the reviewer sends it to bash cordee/bin/cordee key (see cordee/WORKFLOW.md).")
    if read_lines(key)[:1] != [staged()]:
        print("NOTE The batch changed since the quiz was written. If your changes touch what it asks, ask for a new"
              " one.", file=sys.stderr)
    batch.questions = questions(QUIZ, key)
    batch.count = len(batch.questions)
    if batch.level == "high" and batch.count < 3:
        sys.exit('QUIZ.md needs 3 questions or more, each under a "## " heading.')
    if batch.level != "high" and not 1 <= batch.count <= 3:
        sys.exit('QUIZ.md needs 1 to 3 questions, each under a "## " heading.')
    cites = shape(batch.questions, lambda file, first, last: file in batch.changed or file in batch.citable,
                  "of this batch, a contract or the map")
    levels(batch)
    batch.coverage = cover(cites, batch.not_code, batch.hidden)


def shape(found, fits, where):
    """Each question's See line, boxes and right letter, as the workflow wants them. fits tells whether a place, file
    first and last line, may be cited; where says which may. Returns the places cited."""
    cites = []
    for question in found:
        question.cites = []
        places = [place.strip() for place in question.see.split(", ")]
        too_many = sum(1 for place in places if place) > 3
        for place in places:
            file, _, span = place.rpartition(":")
            first, _, last = span.partition("-")
            cite = (file, int(first), int(last or first)) if re.fullmatch(r"[0-9]+(-[0-9]+)?", span) else None
            if too_many or not cite or not fits(*cite):
                sys.exit(f"Question {question.number} needs a See line citing one to three places {where}, as"
                         " 'See code a.py:4, b.py:10-12'.")
            if cite[1] > cite[2]:
                sys.exit(f"Question {question.number} cites {place}, a range that ends before it starts: write the"
                         " lines it means, the first one first.")
            cites.append(cite)
            question.cites.append(cite)
        if not 2 <= question.boxes <= 4:
            sys.exit(f"Question {question.number} needs 2 to 4 boxes.")
        if question.right == "-":
            sys.exit(f"Question {question.number} has no right box in the key: line {question.number + 1} starts with"
                     " its letter, A for the first box.")
    return cites


def levels(batch):
    """Each question cites what its level names, and the quiz asks the levels batch.asks calls for. Notes in batch how
    many questions each level has."""
    for question in batch.questions:
        if question.level not in LEVELS:
            sys.exit(f"Question {question.number} needs its level first on its See line, code, contract or map, as"
                     " 'See code a.py:4' (see cordee/WORKFLOW.md).")
        if not any(fits_level(question.level, file, batch.changed) for file, _, _ in question.cites):
            sys.exit(f"Question {question.number} is a {question.level} question: its See line cites"
                     f" {LEVELS[question.level]}.")
    code = batch.asks["code"]
    if code and not any(question.level == "code" and any(file in code for file, _, _ in question.cites)
                        for question in batch.questions):
        sys.exit(f"QUIZ.md needs a code question citing {' or '.join(code)}, sensitive or high risk code.")
    for level in ("contract", "map"):
        if batch.asks[level] and not any(question.level == level for question in batch.questions):
            sys.exit(f"QUIZ.md needs a {level} question: {batch.asks[level]}.")
    counts = {level: sum(question.level == level for question in batch.questions) for level in LEVELS}
    batch.levels = " ".join(f"{level} {count}" for level, count in counts.items() if count)


def fits_level(level, file, changed):
    contract = file.startswith("cordee/modules/") and file.endswith(".md")
    if level == "code":
        return file in changed and not contract and file not in MAPS
    return contract or (level == "map" and file in MAPS)


def key_path():
    return git("rev-parse", "--git-path", "cordee/quiz-key")


def state():
    """QUIZ.md as it stands, with the dev's boxes."""
    with open(QUIZ, "rb") as file:
        return hashlib.sha1(file.read()).hexdigest()


def read_lines(path):
    """A file's lines, without the CR a Windows editor adds."""
    with open(path, encoding="utf-8", errors="replace", newline="") as file:
        return split_lines(file.read())


def split_lines(text):
    text = text.replace("\r", "")
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n")


def staged():
    return fingerprint(git("write-tree"), commit_or("HEAD", "none"))


def fingerprint(tree, parent):
    """The batch a quiz is for: a tree on top of a commit, "none" for a first commit. The hash git gives that text as
    a blob, worked out here: the journal hashes every commit made since the quiz."""
    text = f"{tree} {parent}".encode()
    return hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest()


def seal(batch, number, letter):
    """What the key holds for a question's right letter. A cat of the key does not show the letter; hashing the four
    letters does, but that takes a script written to cheat."""
    return hashlib.sha256(f"{batch} {number} {letter}".encode()).hexdigest()


def sealed(rows):
    """A key as the reviewer writes it, each right letter sealed. Its question lines are those right after the
    fingerprint that start with one letter or a -: the words of the block come after them."""
    for number, row in enumerate(rows[1:], 1):
        letter, space, hint = row.partition(" ")
        if not re.fullmatch("[A-Z-]", letter):
            break
        if letter in "ABCD":
            rows[number] = seal(rows[0], number, letter) + space + hint
    return rows


def questions(quiz, key_file):
    """Each question of a quiz: its number, level (None without one), boxes, ticked boxes, the ticked box's seal, what
    its See cites, the key's seal for it (- when it seals none of the boxes) and the key's hint. The one reader of the
    key's answers."""
    key = read_lines(key_file)
    batch = key[0] if key else ""
    found = []
    for line in read_lines(quiz):
        if line.startswith("## "):
            found.append(SimpleNamespace(number=len(found) + 1, boxes=0, ticks=0, pick="-", see="-", level=None))
        elif found and line.startswith("See "):
            see = line[4:].strip()
            level, _, places = see.partition(" ")
            if level in LEVELS:
                found[-1].level, see = level, places.strip()
            found[-1].see = see or "-"
        elif found and re.match(r"- \[[ xX]\]", line):
            found[-1].boxes += 1
            if re.match(r"- \[[xX]\]", line):
                found[-1].ticks += 1
                # Past the fourth box, no letter: the form refuses it.
                found[-1].pick = seal(batch, len(found), "ABCD"[found[-1].boxes - 1: found[-1].boxes])
    for question in found:
        answer = key[question.number] if question.number < len(key) else ""
        right, _, hint = answer.partition(" ")
        if re.fullmatch("[A-D]", right):
            sys.exit(f"{key_file} gives the right letter of question {question.number} in clear: the reviewer sends the"
                     " key again to bash cordee/bin/cordee key (learn --key for LEARN.md), which seals it.")
        boxes = [seal(batch, question.number, letter) for letter in "ABCD"[: question.boxes]]
        question.right = right if right in boxes else "-"
        question.hint = hint.lstrip(" ").replace("\t", " ")
        question.see = question.see.replace("\t", " ")
    return found


def cover(cites, not_code, hidden):
    """How much of the staged code the cited places meet: covered hunks, all hunks, and the missed ones as file:line.
    cites holds (file, first, last); not_code tells the paths that are no code, hidden the code git shows as binary. A
    hunk that only deletes is met at the line before it or the one after, so a deleted file at its line 1."""
    covered, total, missed = 0, 0, []
    # Plain a/ and b/ paths and one hunk per change, whatever the dev's diff settings.
    options = ["diff", "--cached", "-U0", "--inter-hunk-context=0", "--no-renames", "--no-color", "--no-ext-diff",
               "--src-prefix=a/", "--dst-prefix=b/"]
    diff = git(*options)
    if hidden:
        diff += "\n" + git("--literal-pathspecs", *options, "--text", "--", *hidden)
    head, code, path = False, False, ""
    for line in lines(diff):
        if line.startswith("diff --git "):
            head, code = True, False
        elif head and line.startswith("--- "):
            path = line[6:]
        elif head and line.startswith("+++ "):
            if line != "+++ /dev/null":
                path = line[6:]
            path = path.removesuffix("\t")
            code, head = not not_code(path), False
        elif code and line.startswith("@@ "):
            start, _, length = line.split(" ")[2][1:].partition(",")
            low = high = int(start)
            if length:
                high = low + int(length) - 1 if length != "0" else low + 1
            total += 1
            if any(file == path and first <= high and last >= low for file, first, last in cites):
                covered += 1
            else:
                missed.append(f"{path}:{low}")
    return covered, total, missed


def feedback(wrong, count, quiz, key_file):
    """Writes under each wrong question of a quiz that has none yet a quoted block, which the parser skips: the key's
    hint, the call to type *quiz feedback*, and optional boxes for the dev to say why. A block already there stays as
    the dev left it. wrong maps a question's number to its hint. Its words are the eight lines the key may hold after
    its answers, in the dev's language."""
    key = read_lines(key_file)
    words = key[count + 1: count + 9] if len(key) >= count + 9 else WORDS
    parts = [[]]
    for line in read_lines(quiz):
        if line.startswith("## "):
            parts.append([])
        parts[-1].append(line)
    rows = []
    for number, part in enumerate(parts):
        if number not in wrong or any(line.startswith(">") for line in part):
            rows += part
            continue
        while part and part[-1] == "":
            part.pop()
        said = f"> {words[0]} {words[1]} {wrong[number]}" if wrong[number] else f"> {words[0]}"
        rows += part + ["", said, f"> {words[2]}", ">", f"> {words[3]}"]
        rows += [f"> - [ ] {word}" for word in words[4:7]] + [f"> - {words[7]}"]
        if number < len(parts) - 1:
            rows.append("")
    write_lines(quiz, rows)


def write_lines(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.writelines(row + "\n" for row in rows)
