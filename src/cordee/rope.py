"""The rope command: the start of a batch."""
import sys

from cordee import git, journal, level, workspace, zones as zone_lib

PENDING = "A quiz waits: answer it with cordee rope answer, or cordee rope skip."


def tension_of(top, ws, zone, cfg):
    start = journal.started(ws, zone)
    if start is None:
        start = "normal" if zone_lib.familiar(top, zone, git.user_email(), cfg) else "taut"
    return journal.tension(ws, zone, start)


def context(top, ws, zones, cfg, rng):
    email = git.user_email()
    tension = {zone: tension_of(top, ws, zone, cfg) for zone in zones}
    familiar = {zone: zone_lib.familiar(top, zone, email, cfg) for zone in zones}
    rate = max(journal.dive_rate(ws, zone) for zone in zones)
    dive = rng.random() < rate or any(journal.skipped(ws, zone) for zone in zones)
    return level.Context(tension, familiar, [], False, dive)


def budget_line(top, ws, zones, cfg):
    tension = {zone: tension_of(top, ws, zone, cfg) for zone in zones}
    worst = level.strictest(list(tension.values()))
    first = next(zone for zone in zones if tension[zone] == worst)
    max_zones, max_unfamiliar = level.BUDGET[worst]
    return f"Budget: {max_zones} zones, {max_unfamiliar} unfamiliar ({worst} in {first})"


def taut_zones(top, ws, cfg):
    named = []
    for record in journal.records(ws):
        if record.kind == "start":
            named += [word.rpartition("=")[0] for word in record.words.split(",") if word]
    named = list(dict.fromkeys(named))
    return [zone for zone in named if tension_of(top, ws, zone, cfg) == "taut"]


def main(argv):
    top = git.toplevel()
    ws = workspace.path(top)
    if argv[:1] == ["intent"]:
        (ws / "intent.md").write_text(sys.stdin.read(), encoding="utf-8")
        return 0
    if (ws / "quiz.md").exists() or (ws / "draft.md").exists():
        print(PENDING)
        return 2
    cfg = workspace.config(ws)
    if argv:
        print(budget_line(top, ws, argv, cfg))
        return 0
    taut = taut_zones(top, ws, cfg)
    print(f"Taut zones: {', '.join(taut)}" if taut else "No taut zone.")
    return 0
