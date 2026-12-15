"""The local journal: one append-only line per event, and the tension and dive rate replayed from it."""
import time
from collections import namedtuple

STEPS = ("slack", "normal", "taut")
CANCELLING = ("retry-batch", "unclear-question")
DIVE_START = 0.2
DIVE_CAP = 0.8

Record = namedtuple("Record", "epoch batch kind zones value words")


def append(ws, batch, kind, zones, value, words="", now=None):
    epoch = time.time() if now is None else now
    words = words.replace("\t", " ").replace("\n", " ")
    line = "\t".join(["v1", str(epoch), batch, kind, ",".join(zones), value, words])
    with open(ws / "journal.tsv", "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def records(ws):
    path = ws / "journal.tsv"
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) < 6 or parts[0] != "v1":
            continue
        parts += [""] * (7 - len(parts))
        out.append(Record(float(parts[1]), parts[2], parts[3], [z for z in parts[4].split(",") if z], parts[5],
                          parts[6]))
    return out


def _counted(ws, zone):
    """The zone's answers as (form, result, batch), misses dropped when their batch carries a cancelling tag."""
    recs = records(ws)
    cancelled = {r.batch for r in recs if r.kind == "tag" and r.value in CANCELLING}
    for r in recs:
        if r.kind == "answer" and zone in r.zones:
            form, result = r.value.split(":")
            if result != "right" and r.batch in cancelled:
                continue
            yield form, result, r.batch


def _replay(ws, zone, start):
    level, run = STEPS.index(start), 0
    for form, result, _ in _counted(ws, zone):
        if form != "high":
            continue
        if result != "right":
            level, run = STEPS.index("taut"), 0
        else:
            run += 1
            if run == 3 and level > 0:
                level, run = level - 1, 0
    return level, run


def moves_to_taut(ws, batches):
    """How many times a counted high miss in one of the batches sent a zone to taut from a looser step."""
    zones = {z for r in records(ws) if r.kind == "answer" for z in r.zones}
    moves = 0
    for zone in zones:
        level, run = STEPS.index(started(ws, zone) or "normal"), 0
        for form, result, batch in _counted(ws, zone):
            if form != "high":
                continue
            if result != "right":
                moves += batch in batches and level != STEPS.index("taut")
                level, run = STEPS.index("taut"), 0
            else:
                run += 1
                if run == 3 and level > 0:
                    level, run = level - 1, 0
    return moves


def tension(ws, zone, start):
    return STEPS[_replay(ws, zone, start)[0]]


def streak(ws, zone):
    return _replay(ws, zone, started(ws, zone) or "normal")[1]


def dive_rate(ws, zone):
    rate, run = DIVE_START, 0
    for form, result, _ in _counted(ws, zone):
        if form != "dive":
            continue
        if result != "right":
            rate, run = min(rate * 2, DIVE_CAP), 0
        else:
            run += 1
            if run == 3:
                rate, run = DIVE_START, 0
    return rate


def skipped(ws, zone):
    mine = [r for r in records(ws) if zone in r.zones and r.kind != "start"]
    return bool(mine) and mine[-1].kind == "skip"


def started(ws, zone):
    for r in records(ws):
        if r.kind == "start":
            for word in r.words.split(","):
                name, _, step = word.rpartition("=")
                if name == zone:
                    return step
    return None


def caught(ws, since):
    return sum(1 for r in records(ws) if r.kind == "tag" and r.value == "retry-batch" and r.epoch >= since)
