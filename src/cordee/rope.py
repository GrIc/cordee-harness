"""cordee rope and its commands, from the start of a batch to the review of the last ones."""
import dataclasses
import itertools
import json
import os
import random
import secrets
import shutil
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

from cordee import diff, editor, git, journal, level, paths, progress, quiz, terminal, workspace, zones as zone_lib
from cordee.model import Form, Kind, Level, Outcome, Tag, Tension

TAGS = list(Tag)
ASKS = 3
REVIEWED = 30
LONG_QUIZ = 30 * 60
COMMANDS = ("intent", "measure", "seal", "check", "answer", "tag", "skip", "diff", "review")
PENDING = ("A quiz waits for the human: ask them to run cordee rope answer in their own terminal, or "
           "cordee rope skip. Do nothing else.")


def tension_of(top, ws, zone, cfg):
    start = journal.started(ws, zone)
    if start is None:
        start = Tension.first(zone_lib.familiar(top, zone, git.user_email(), cfg))
    return journal.tension(ws, zone, start)


def context(top, ws, zones, cfg, rng):
    email = git.user_email()
    tension = {zone: tension_of(top, ws, zone, cfg) for zone in zones}
    familiar = {zone: zone_lib.familiar(top, zone, email, cfg) for zone in zones}
    rate = max(journal.dive_rate(ws, zone) for zone in zones)
    dive = rng.random() < rate or any(journal.skipped(ws, zone) for zone in zones)
    return level.Context(tension, familiar, [], False, dive)


def draw_hunks(change, ctx, cfg, n, rng):
    """Up to n distinct hunks, the likelier the more the code deserves a question."""
    def weight(hunk):
        zone = zone_lib.zone_of(hunk.path, cfg.zone_depth)
        weights = [1]
        if paths.is_sensitive(hunk.path, cfg):
            weights.append(3)
        if not ctx.familiar[zone] or ctx.tension[zone] is Tension.TAUT:
            weights.append(2)
        return max(weights)

    # As for the zones, a batch without code still gets its dives, from its tests.
    code = {path for path in change.files if zone_lib.is_code(path, cfg)} or set(change.files)
    left = [hunk for hunk in change.hunks if hunk.path in code and hunk.path not in change.binary
            and zone_lib.zone_of(hunk.path, cfg.zone_depth) in ctx.tension]
    drawn = []
    while left and len(drawn) < n:
        pick = rng.choices(left, [weight(hunk) for hunk in left])[0]
        left.remove(pick)
        drawn.append(pick)
    return drawn


def budget_line(top, ws, zones, cfg):
    tension = {zone: tension_of(top, ws, zone, cfg) for zone in zones}
    worst = Tension.strictest(tension.values())
    first = next(zone for zone in zones if tension[zone] is worst)
    return f"Budget: {worst.max_zones} zones, {worst.max_unfamiliar} unfamiliar ({worst} in {first})"


def passed_zones(top, args, cfg):
    """The zones measure would give the paths passed, and the arguments that are not paths in the repo. A zone of
    tests or docs alone does not count, as at measure, unless no path holds code."""
    code, other, unknown = [], [], []
    for arg in args:
        written = arg.replace("\\", "/")
        path = Path(top, written)
        name = os.path.relpath(path, top).replace(os.sep, "/")
        # A word that is no file could be a typo of a command; a zone still to create is written as a path.
        if name.split("/")[0] == ".." or not (path.exists() or "/" in written):
            unknown.append(arg)
            continue
        name += "" if path.is_file() else "/"
        (code if zone_lib.is_code(name, cfg) else other).append(zone_lib.zone_of(name, cfg.zone_depth))
    return list(dict.fromkeys(code or other)), unknown


def taut_zones(top, ws, cfg, zones=()):
    named = dict.fromkeys([*journal.starts(ws), *zones])
    return [zone for zone in named if tension_of(top, ws, zone, cfg) is Tension.TAUT]


def replayed(ws, zones):
    starts = journal.starts(ws)
    return {zone: journal.tension(ws, zone, starts[zone]) for zone in zones}


def month_start():
    now = time.localtime()
    return time.mktime((now.tm_year, now.tm_mon, 1, 0, 0, 0, 0, 0, -1))


def uncommitted(top, ws, change):
    """True when the last graded batch is still in the working tree, on the HEAD it was measured on. After a
    retry-batch its files differ from HEAD by design: the agent fixes them and the human asks for a new measure."""
    if not (ws / "last.json").exists():
        return False
    last = json.loads((ws / "last.json").read_text(encoding="utf-8"))
    retried = any(r.value == Tag.RETRY_BATCH and r.batch == last["batch"] for r in journal.records(ws, Kind.TAG))
    return not retried and last.get("head") == diff.head(top) and bool(set(last["files"]) & set(change.files))


def drop_measured(top, ws):
    """Forgets an earlier measure never sealed. Once HEAD moved, its batch was committed without its quiz: a skip."""
    if not (ws / "pending.json").exists():
        return
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    if pending.get("head") != diff.head(top):
        journal.append(ws, pending["batch"], Kind.SKIP, pending["zones"], pending["level"])
    (ws / "pending.json").unlink()


def draw(ws, batch):
    """The same batch always draws the same dive, so measuring it again cannot steer the dive; the salt, out of the
    repo, keeps the draw from being read off the diff alone."""
    salt = ws / "salt"
    if not salt.exists():
        salt.write_text(secrets.token_hex(16), encoding="utf-8")
    return random.Random(f"{salt.read_text(encoding='utf-8')} {batch}")


def measure(top, ws, cfg, keep):
    drop_measured(top, ws)
    change = diff.measure(top, cfg)
    if not change.files:
        return 0
    if uncommitted(top, ws, change):
        print("Commit the previous batch first, then run cordee rope measure again.")
        return 1
    zones = zone_lib.of_change(change, cfg)
    batch = diff.batch_id(top)
    rng = draw(ws, batch)
    ctx = dataclasses.replace(context(top, ws, zones, cfg, rng),
                              sensitive=[path for path in change.files if paths.is_sensitive(path, cfg)])
    reasons = level.over_budget(change, zones, ctx)
    # Spec 4: only a batch kept over budget goes to L2 with one more question.
    ctx.kept = keep and bool(reasons)
    lvl = level.level(change, zones, ctx, cfg)
    if lvl is Level.L0:
        (ws / "intent.md").unlink(missing_ok=True)
        return 0
    if not (ws / "intent.md").exists():
        again = "cordee rope measure --keep" if keep else "cordee rope measure"
        print(f"No intent: run cordee rope intent '<intent>', then {again} again.")
        return 1
    new = [zone for zone in zones if journal.started(ws, zone) is None]
    if new:
        steps = ",".join(f"{zone}={Tension.first(ctx.familiar[zone])}" for zone in new)
        journal.append(ws, batch, Kind.START, new, "", steps)
    if reasons and not keep:
        print("\n".join(reasons))
        print("Propose a split, or run cordee rope measure --keep if the human keeps the batch.")
        return 3
    dives = draw_hunks(change, ctx, cfg, lvl.questions + ctx.kept - 1, rng)
    cited = [f"{top}/{hunk.path}:{hunk.start}-{hunk.end}" for hunk in dives]
    pending = {"batch": batch, "level": lvl, "zones": zones, "questions": 1 + len(cited), "dives": cited,
               "kept": ctx.kept, "sealed_at": None, "files": change.files, "head": diff.head(top)}
    (ws / "pending.json").write_text(json.dumps(pending, indent=2), encoding="utf-8")
    print(f"Intent: {ws / 'intent.md'}")
    print("Diff: run cordee rope diff")
    if cited:
        print(f"Questions: {pending['questions']}, the first high, then {len(cited)} on a hunk of code:")
    else:
        print("Questions: 1, the high question.")
    for place in cited:
        print(f"  dive: {place}")
    print("End the opening with these two lines, in the human's language:")
    print(f"  {progress.header(ws, zones, journal.starts(ws))}")
    print(f"  {quiz.INSTRUCTION}")
    print(f"Write the draft to {ws / 'draft.md'}, then run cordee rope seal.")
    print(f"The card goes to {ws / 'card.md'}.")
    return 0


def seal(top, ws, argv=()):
    if not (ws / "pending.json").exists():
        print("No batch measured: run cordee rope measure first.")
        return 1
    if not (ws / "draft.md").exists():
        print(f"No draft: write {ws / 'draft.md'} first.")
        return 1
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    if diff.batch_id(top) != pending["batch"]:
        print(f"The batch changed since cordee rope measure: delete {ws / 'draft.md'}, "
              "then run cordee rope measure again.")
        return 1
    quiz_md = workspace.quiz_file(top)
    if quiz_md.exists() and not (ws / "key").exists():
        print(f"{quiz_md} is not the rope's: move it away, then run cordee rope seal again.")
        return 1
    opening, questions, problems = quiz.parse_draft((ws / "draft.md").read_text(encoding="utf-8"), top)
    if len(questions) != pending["questions"]:
        problems.append(f"{len(questions)} questions, write {pending['questions']}.")
    for number, question in enumerate(questions, 1):
        form = quiz.form_of(number)
        if question.form != form:
            problems.append(f"Question {number}: form {question.form}, write {form}.")
        if form is Form.DIVE and number - 2 < len(pending["dives"]):
            hunk_path = pending["dives"][number - 2].rpartition(":")[0]
            if not any(entry.rpartition(":")[0] == hunk_path or entry == hunk_path for entry in question.see):
                problems.append(f"Question {number}: See must cite {pending['dives'][number - 2]}.")
    if problems:
        print("\n".join(problems))
        return 1
    try:
        git.exclude(quiz_md.name, top)
    except OSError as error:
        # Codex keeps .git read-only in its sandbox.
        print(f"Cannot write {error.filename}: ask the human to add the line /{quiz_md.name} to it, then run "
              "cordee rope seal again.")
        return 1
    intent = (ws / "intent.md").read_text(encoding="utf-8")
    text, key = quiz.seal(intent, opening, questions, top, random.Random())
    quiz_md.write_text(text, encoding="utf-8")
    (ws / "key").write_text("\n".join(key) + "\n", encoding="utf-8")
    (ws / "draft.md").unlink()
    pending["sealed_at"] = time.time()
    (ws / "pending.json").write_text(json.dumps(pending, indent=2), encoding="utf-8")
    print(f"Sealed: {quiz_md} waits for the human.")
    if "--no-open" not in argv:
        editor.open_file(quiz_md)
        other = editor.fallback(os.environ)
        if other:
            print(f"If {other} did not open it, the human runs {other} {quiz_md}, or cordee rope answer, "
                  "in their own terminal.")
    return 0


def sealed(top, ws, verb):
    """True when a quiz waits for its answers, else says why there is none to check or answer."""
    if not (ws / "key").exists():
        print(f"No quiz to {verb}: wait until the agent runs cordee rope seal.")
        return False
    if not workspace.quiz_file(top).exists():
        print("QUIZ.md is gone from the repo's root: run cordee rope skip.")
        return False
    return True


def check(top, ws, cfg, answered=False):
    if not sealed(top, ws, "check"):
        return 1
    quiz_md = workspace.quiz_file(top)
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    results = quiz.grade(quiz_md.read_text(encoding="utf-8"),
                         (ws / "key").read_text(encoding="utf-8").splitlines())
    # "I don't know" is a box too, so an empty question means the editor has not saved QUIZ.md yet. Not after
    # answer: it ticks the boxes itself, and an empty question there is a reply never given in its tries.
    if not answered and any(result.problem == quiz.UNTICKED for result in results):
        print("Save QUIZ.md in your editor, then run cordee rope check again.")
        return 1
    before = replayed(ws, pending["zones"])
    journal.append(ws, pending["batch"], Kind.BATCH, pending["zones"], pending["level"])
    for result in results:
        zones = pending["zones"]
        if result.form is Form.DIVE:
            hunk = pending["dives"][result.number - 2].rpartition(":")[0]
            zones = [zone_lib.zone_of(hunk.removeprefix(top + "/"), cfg.zone_depth)]
        journal.append(ws, pending["batch"], Kind.ANSWER, zones, f"{result.form}:{result.outcome}")
        print(f"Question {result.number}: {result.outcome.says}")
        if result.outcome is not Outcome.RIGHT:
            print(f"  Hint: {result.hint}")
        if result.problem:
            print(f"  Problem: {result.problem}")
    if (ws / "card.md").exists():
        print(f"Where: {', '.join(pending['zones'])} ({', '.join(pending['files'])})")
        os.replace(ws / "card.md", ws / "last-card.md")
        print(terminal.readable((ws / "last-card.md").read_text(encoding="utf-8"), ws / "last-card.md"), end="")
    else:
        (ws / "last-card.md").unlink(missing_ok=True)
    for line in progress.after(before, replayed(ws, pending["zones"]), journal.caught(ws, month_start())):
        print(line)
    pending["graded_at"] = time.time()
    with open(ws / "times.tsv", "a", encoding="utf-8") as handle:
        handle.write(f"{pending['batch']}\t{pending['sealed_at']}\t{pending['graded_at']}\n")
    (ws / "last.json").write_text(json.dumps(pending, indent=2), encoding="utf-8")
    # The repo may be on another drive than ~/.cordee, where os.replace fails.
    shutil.move(quiz_md, ws / "last-quiz.md")
    for name in ("pending.json", "key"):
        (ws / name).unlink()
    (ws / "intent.md").unlink(missing_ok=True)
    return 0


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return None


def tick(lines, number, choice):
    """Ticks the choice-th box of question number in lines, and clears the others."""
    current, seen = 0, 0
    for index, line in enumerate(lines):
        heading = quiz.SEALED_HEADING.fullmatch(line)
        if heading:
            current, seen = question_number(line), 0
        elif current == number and quiz.SEALED_BOX.fullmatch(line):
            seen += 1
            lines[index] = ("- [x]" if seen == choice else "- [ ]") + line[5:]


def question_number(heading):
    return int(heading[3:].split(".")[0])


def answer(top, ws, cfg):
    if not sealed(top, ws, "answer"):
        return 1
    if not terminal.human():
        print("No terminal here: the human runs cordee rope answer in their own terminal.")
        return 1
    quiz_md = workspace.quiz_file(top)
    lines = quiz_md.read_text(encoding="utf-8").split("\n")
    opening = list(itertools.takewhile(lambda line: not quiz.SEALED_HEADING.fullmatch(line), lines))
    print(terminal.readable("\n".join(opening), quiz_md).rstrip())
    questions = {}
    for line in lines[len(opening):]:
        box = quiz.SEALED_BOX.fullmatch(line)
        if quiz.SEALED_HEADING.fullmatch(line):
            number = question_number(line)
            questions[number] = [line[3:]]
        elif box:
            questions[number].append(box.group(3) or box.group(4))
    for number, (title, *boxes) in questions.items():
        print(f"\n{title}")
        for choice, text in enumerate(boxes, 1):
            print(f"  {choice}. {text}")
        for _ in range(ASKS):
            reply = ask("Answer 1 to 4: ")
            if reply in ("1", "2", "3", "4"):
                tick(lines, number, int(reply))
                break
    quiz_md.write_text("\n".join(lines), encoding="utf-8")
    print()
    code = check(top, ws, cfg, answered=True)
    last = json.loads((ws / "last.json").read_text(encoding="utf-8"))
    for _ in range(ASKS):
        line = ask(f"Tags ({', '.join(TAGS)}, then -- words), empty for none: ")
        if not line:
            break
        if record_tags(ws, last["batch"], last["zones"], line):
            follow_up(ws, last["batch"], last["zones"], line)
            break
        print(f"Tags: {', '.join(TAGS)}.")
    return code


def record_tags(ws, batch, zones, line):
    """Writes one tag record per tag in the line; False, and nothing written, when a tag is unknown."""
    tags, _, words = line.partition(" -- ")
    tags = tags.split()
    if not tags or any(tag not in TAGS for tag in tags):
        return False
    for tag in tags:
        journal.append(ws, batch, Kind.TAG, zones, tag, words.strip())
    return True


def follow_up(ws, batch, zones, line):
    for tag in line.partition(" -- ")[0].split():
        to_do(ws, batch, zones, Tag(tag))


def to_do(ws, batch, zones, tag):
    if tag.recalls:
        earlier = [r for r in journal.records(ws, Kind.TAG)
                   if r.value == tag and r.batch != batch and set(r.zones) & set(zones)]
        for r in earlier[-3:]:
            print(f"Earlier {tag}: {r.words or 'no words'} ({r.batch})")
    if tag.advice:
        print(tag.advice)


def relay(ws):
    """The last graded batch's tags the agent acts on, each printed once: they are typed in the human's terminal,
    which the agent never reads."""
    if not (ws / "last.json").exists():
        return
    last = json.loads((ws / "last.json").read_text(encoding="utf-8"))
    mark = ws / "relayed"
    shown = float(mark.read_text(encoding="utf-8")) if mark.exists() else 0
    new = [r for r in journal.records(ws, Kind.TAG)
           if r.batch == last["batch"] and r.epoch > shown and Tag(r.value).advice]
    for r in new:
        print(f"{r.value} on the last batch: {r.words or 'no words'}")
        to_do(ws, r.batch, r.zones, Tag(r.value))
    if new:
        mark.write_text(repr(new[-1].epoch), encoding="utf-8")


def tag(ws, argv):
    if not (ws / "last.json").exists():
        print("No graded batch: tag after cordee rope check.")
        return 1
    last = json.loads((ws / "last.json").read_text(encoding="utf-8"))
    tags = list(itertools.takewhile(lambda word: word in TAGS, argv))
    words = argv[len(tags):]
    line = " ".join(tags) + " -- " + " ".join(words[1:] if words[:1] == ["--"] else words)
    if not tags:
        print(f"Tags: {', '.join(TAGS)}. Run cordee rope tag <tags> [words].")
        return 1
    record_tags(ws, last["batch"], last["zones"], line)
    follow_up(ws, last["batch"], last["zones"], line)
    return 0


def skip(top, ws):
    if not (ws / "pending.json").exists():
        print("No quiz to skip: nothing waits, go on.")
        return 1
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    journal.append(ws, pending["batch"], Kind.SKIP, pending["zones"], pending["level"])
    if (ws / "key").exists():
        workspace.quiz_file(top).unlink(missing_ok=True)
    for name in ("key", "draft.md", "pending.json", "intent.md"):
        (ws / name).unlink(missing_ok=True)
    return 0


def share(part, whole):
    return f"{round(100 * part / whole)}% ({part} of {whole})" if whole else "none"


def review(ws):
    recs = journal.records(ws)
    batches = list(dict.fromkeys(r.batch for r in recs if r.kind in (Kind.BATCH, Kind.SKIP)))[-REVIEWED:]
    mine = [r for r in recs if r.batch in batches]
    kinds = Counter(r.kind for r in mine)
    tags = Counter(r.value for r in mine if r.kind == Kind.TAG)
    times = {}
    if (ws / "times.tsv").exists():
        for row in (ws / "times.tsv").read_text(encoding="utf-8").splitlines():
            name, sealed, done = row.split("\t")
            times[name] = float(done) - float(sealed)
    taken = [times[name] for name in batches if name in times]
    quick = [t for t in taken if t <= LONG_QUIZ]
    print(f"Batches: {len(batches)}")
    print(f"Answered: {share(kinds[Kind.BATCH], kinds[Kind.BATCH] + kinds[Kind.SKIP])}")
    print(f"Skips: {kinds[Kind.SKIP]}")
    print(f"Caught by retry-batch: {tags[Tag.RETRY_BATCH]}")
    print(f"Unclear questions: {share(tags[Tag.UNCLEAR_QUESTION], kinds[Kind.ANSWER])}")
    print(f"Moves to taut: {journal.moves_to_taut(ws, set(batches))}")
    if quick:
        minutes, seconds = divmod(round(statistics.median(quick)), 60)
        print(f"Median quiz time: {minutes} min {seconds:02d} s, {len(taken) - len(quick)} left out (over 30 min)")
    else:
        print(f"Median quiz time: none, {len(taken) - len(quick)} left out (over 30 min)")
    print("Token share: read it in /usage.")
    return 0


def main(argv):
    top = git.toplevel()
    ws = workspace.path(top)
    if argv[:1] == ["diff"]:
        print(diff.text(top))
        return 0
    if argv[:1] == ["seal"]:
        return seal(top, ws, argv)
    if argv[:1] == ["tag"]:
        return tag(ws, argv[1:])
    if argv[:1] == ["skip"]:
        return skip(top, ws)
    if argv[:1] == ["review"]:
        return review(ws)
    cfg = workspace.config(ws)
    if argv[:1] == ["check"]:
        return check(top, ws, cfg)
    if argv[:1] == ["answer"]:
        return answer(top, ws, cfg)
    # Grading clears intent.md: the next batch's intent would go with it.
    if (ws / "key").exists() or (ws / "draft.md").exists():
        print(PENDING)
        return 2
    if argv[:1] == ["intent"]:
        text = " ".join(argv[1:]) + "\n" if argv[1:] else sys.stdin.read()
        (ws / "intent.md").write_text(text, encoding="utf-8")
        return 0
    if argv[:1] == ["measure"]:
        return measure(top, ws, cfg, "--keep" in argv)
    zones, unknown = passed_zones(top, argv, cfg)
    if unknown:
        print(f"Not a path in the repo: {', '.join(unknown)}. Commands: {', '.join(COMMANDS)}. "
              "Else pass the folders you expect to touch, as src/billing; write a folder still to create with a "
              "slash, as src/export/.")
        return 1
    if zones:
        print(budget_line(top, ws, zones, cfg))
    taut = taut_zones(top, ws, cfg, zones)
    print(f"Taut zones: {', '.join(taut)}" if taut else "No taut zone.")
    relay(ws)
    return 0
