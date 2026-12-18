"""cordee rope and its commands, from the start of a batch to the review of the last ones."""
import dataclasses
import json
import os
import random
import secrets
import statistics
import time
from collections import Counter
from pathlib import Path

from cordee import diff, git, journal, level, paths, progress, workspace, zones as zone_lib
from cordee.model import Form, Kind, Level, Outcome, Tag, Tension

REVIEWED = 30
LONG_QUIZ = 30 * 60
LISTED = 5
COMMANDS = ("measure", "record", "bypass", "review")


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
    """True when the last recorded batch is still in the working tree, on the HEAD it was measured on. After a
    retry-batch its files differ from HEAD by design: the agent fixes them and the human asks for a new measure."""
    if not (ws / "last.json").exists():
        return False
    last = json.loads((ws / "last.json").read_text(encoding="utf-8"))
    retried = any(r.value == Tag.RETRY_BATCH and r.batch == last["batch"] for r in journal.records(ws, Kind.TAG))
    return not retried and last.get("head") == diff.head(top) and bool(set(last["files"]) & set(change.files))


def parent(pending):
    """The commit the batch was measured on, which stays its commit's parent even once amended."""
    return pending["head"] or diff.EMPTY_TREE


def drop_measured(top, ws):
    """Forgets an earlier measure never recorded. Once HEAD moved, its batch was committed without its quiz: a skip."""
    if not (ws / "pending.json").exists():
        return
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    if pending["head"] != diff.head(top):
        journal.append(ws, pending["batch"], Kind.SKIP, pending["zones"], pending["level"], parent(pending))
    (ws / "pending.json").unlink()


def draw(ws, batch):
    """The same batch always draws the same dive, so measuring it again cannot steer the dive; the salt, out of the
    repo, keeps the draw from being read off the diff alone."""
    salt = ws / "salt"
    if not salt.exists():
        salt.write_text(secrets.token_hex(16), encoding="utf-8")
    return random.Random(f"{salt.read_text(encoding='utf-8')} {batch}")


def sensitive_files(change, cfg):
    return [path for path in change.files if paths.is_sensitive(path, cfg)]


def is_guided(ctx):
    return any(t is Tension.TAUT for t in ctx.tension.values()) or not all(ctx.familiar.values())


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
    ctx = dataclasses.replace(context(top, ws, zones, cfg, rng), sensitive=sensitive_files(change, cfg))
    reasons = level.over_budget(change, zones, ctx)
    # Spec 4: only a batch kept over budget goes to L2 with one more question.
    ctx.kept = keep and bool(reasons)
    lvl = level.level(change, zones, ctx, cfg)
    if lvl is Level.L0:
        return 0
    new = [zone for zone in zones if journal.started(ws, zone) is None]
    if new:
        steps = ",".join(f"{zone}={Tension.first(ctx.familiar[zone])}" for zone in new)
        journal.append(ws, batch, Kind.START, new, "", steps)
    if reasons and not keep:
        print("\n".join(reasons))
        print("Propose a split, or run cordee rope measure --keep if the human keeps the batch.")
        return 3
    dives = draw_hunks(change, ctx, cfg, lvl.questions + ctx.kept - 1, rng)
    cited = [f"{hunk.path}:{hunk.start}-{hunk.end}" for hunk in dives]
    pending = {"batch": batch, "level": lvl, "zones": zones, "questions": 1 + len(cited), "dives": cited,
               "kept": ctx.kept, "measured_at": time.time(), "files": change.files, "head": diff.head(top)}
    (ws / "pending.json").write_text(json.dumps(pending, indent=2), encoding="utf-8")
    if cited:
        print(f"Questions: {pending['questions']}, the first high, then one on the block around each place:")
    else:
        print("Questions: 1, the high question.")
    for place in cited:
        print(f"  dive: {place}")
    print(progress.header(ws, zones, journal.starts(ws)))
    if is_guided(ctx):
        print("Mode: guided (taut or unfamiliar) - visual + concrete trace first, show drawn blocks in chat, "
              "one simple question per point.")
    print(f"Once the human answered: {usage(pending['questions'])}")
    print("Only if the human says they have no time: cordee rope bypass.")
    return 0


def usage(questions):
    return (f"cordee rope record <{questions} x right, wrong or idk> [tags] [-- the human's words]. "
            f"Tags: {', '.join(Tag)}.")


def record(ws, cfg, argv):
    """Journals the answers of the measured batch, with the human's tags. Tags alone go to the last recorded one: the
    human may contest a grade, or find the agent's error, once it is written."""
    end = argv.index("--") if "--" in argv else len(argv)
    given, words = argv[:end], " ".join(argv[end + 1:])
    outcomes = [word for word in given if word in list(Outcome)]
    tags = [Tag(word) for word in given if word in list(Tag)]
    measured = (ws / "pending.json").exists()
    late = not measured and not outcomes and bool(tags) and (ws / "last.json").exists()
    if not measured and not late:
        print("No batch measured: run cordee rope measure first.")
        return 1
    batch = json.loads((ws / ("last.json" if late else "pending.json")).read_text(encoding="utf-8"))
    questions = 0 if late else batch["questions"]
    if len(outcomes) != questions or len(outcomes) + len(tags) != len(given) or (words and not tags):
        print(usage(questions))
        return 1
    before = replayed(ws, batch["zones"])
    if measured:
        record_answers(ws, cfg, batch, outcomes)
    for tag in tags:
        journal.append(ws, batch["batch"], Kind.TAG, batch["zones"], tag, words)
        to_do(ws, batch["batch"], batch["zones"], tag)
    for line in progress.after(before, replayed(ws, batch["zones"]), journal.caught(ws, month_start())):
        print(line)
    return 0


def record_answers(ws, cfg, pending, outcomes):
    journal.append(ws, pending["batch"], Kind.BATCH, pending["zones"], pending["level"], parent(pending))
    journal.append(ws, pending["batch"], Kind.ANSWER, pending["zones"], f"{Form.HIGH}:{outcomes[0]}")
    for place, outcome in zip(pending["dives"], outcomes[1:]):
        zone = zone_lib.zone_of(place.rpartition(":")[0], cfg.zone_depth)
        journal.append(ws, pending["batch"], Kind.ANSWER, [zone], f"{Form.DIVE}:{outcome}")
    with open(ws / "times.tsv", "a", encoding="utf-8") as handle:
        handle.write(f"{pending['batch']}\t{pending['measured_at']}\t{time.time()}\n")
    os.replace(ws / "pending.json", ws / "last.json")


def offers_undeploy(run):
    """True at 3, 5, 8, 13... bypasses in a row: a human who keeps Cordee is asked less and less often."""
    step, following = 3, 5
    while step < run:
        step, following = following, step + following
    return run == step


def bypass(ws):
    """Lets the measured batch through without its quiz. It says nothing of what the human knows, so it neither costs
    anything nor clears the dive an earlier skip left due."""
    if not (ws / "pending.json").exists():
        print("No batch measured: run cordee rope measure first.")
        return 1
    pending = json.loads((ws / "pending.json").read_text(encoding="utf-8"))
    journal.append(ws, pending["batch"], Kind.BYPASS, pending["zones"], pending["level"], parent(pending))
    os.replace(ws / "pending.json", ws / "last.json")
    print("Bypassed, at no cost for the next batch. Commit this one locally.")
    run = journal.bypassed_in_a_row(ws)
    if offers_undeploy(run):
        print(f"{run} batches bypassed in a row: offer the human to take Cordee off this repo "
              "(cordee undeploy). On a no, go on as before.")
    return 0


def to_do(ws, batch, zones, tag):
    if tag.recalls:
        earlier = [r for r in journal.records(ws, Kind.TAG)
                   if r.value == tag and r.batch != batch and set(r.zones) & set(zones)]
        for r in earlier[-3:]:
            print(f"Earlier {tag}: {r.words or 'no words'} ({r.batch})")
    if tag.advice:
        print(tag.advice)


def share(part, whole):
    return f"{round(100 * part / whole)}% ({part} of {whole})" if whole else "none"


def unroped_commits(top, cfg, parents):
    """The human's commits since the first of the roped batches' parents that start from none of them, as "sha subject"
    from the latest, and how many commits were looked at. Those that would be L0 anyway are left out."""
    if not parents:
        return [], 0
    since = "HEAD" if parents[0] == diff.EMPTY_TREE else f"{parents[0]}..HEAD"
    log = git.run("log", "--first-parent", "--no-merges", "--no-show-signature", "--fixed-strings",
                  "--regexp-ignore-case", f"--author=<{git.user_email()}>", "--format=%H%x09%P%x09%h %s", since,
                  cwd=top, check=False) or ""
    unroped, looked_at = [], 0
    for line in filter(None, log.split("\n")):
        commit, start, title = line.split("\t", 2)
        start = start or diff.EMPTY_TREE
        change = diff.committed(top, start, commit, cfg)
        if not sensitive_files(change, cfg) and level.is_harmless(change, cfg):
            continue
        looked_at += 1
        if start not in parents:
            unroped.append(title)
    return unroped, looked_at


def review(top, ws, cfg):
    recs = journal.records(ws)
    batches = list(dict.fromkeys(r.batch for r in recs if r.kind in journal.ROPED))[-REVIEWED:]
    mine = [r for r in recs if r.batch in batches]
    kinds = Counter(r.kind for r in mine)
    tags = Counter(r.value for r in mine if r.kind == Kind.TAG)
    times = {}
    if (ws / "times.tsv").exists():
        for row in (ws / "times.tsv").read_text(encoding="utf-8").splitlines():
            name, start, end = row.split("\t")
            times[name] = float(end) - float(start)
    taken = [times[name] for name in batches if name in times]
    quick = [t for t in taken if t <= LONG_QUIZ]
    print(f"Batches: {len(batches)}")
    print(f"Answered: {share(kinds[Kind.BATCH], kinds[Kind.BATCH] + kinds[Kind.SKIP])}")
    print(f"Bypassed: {kinds[Kind.BYPASS]}")
    print(f"Skips: {kinds[Kind.SKIP]}")
    # Batches journaled before decision 142 have no parent.
    parents = [r.words for r in mine if r.kind in journal.ROPED and r.words]
    unroped, looked_at = unroped_commits(top, cfg, parents)
    print(f"Unroped commits: {share(len(unroped), looked_at)}")
    for title in unroped[:LISTED]:
        print(f"  {title}")
    if len(unroped) > LISTED:
        print(f"  {len(unroped) - LISTED} more.")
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
    if workspace.is_off(top):
        print("Cordee is off in this repo: work without the rope. Only if the human wants it back: cordee deploy.")
        return 0
    ws = workspace.path(top)
    cfg = workspace.config(ws)
    if argv[:1] == ["review"]:
        return review(top, ws, cfg)
    if argv[:1] == ["record"]:
        return record(ws, cfg, argv[1:])
    if argv[:1] == ["bypass"]:
        return bypass(ws)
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
    return 0
