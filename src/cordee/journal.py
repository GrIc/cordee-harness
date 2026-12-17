"""The local journal: one append-only line per event, and the tension and dive rate replayed from it."""
import time
from collections import namedtuple
from itertools import pairwise, takewhile

from cordee.model import Form, Kind, Outcome, Tag, Tension

DIVE_START = 0.2
DIVE_CAP = 0.8
# How a batch above L0 can end.
ROPED = (Kind.BATCH, Kind.SKIP, Kind.BYPASS)

Record = namedtuple("Record", "epoch batch kind zones value words")


def append(ws, batch, kind, zones, value, words="", now=None):
    epoch = time.time() if now is None else now
    words = words.replace("\t", " ").replace("\n", " ")
    line = "\t".join(["v1", str(epoch), batch, kind, ",".join(zones), value, words])
    with open(ws / "journal.tsv", "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def records(ws, *kinds):
    """The journal's records, of the given kinds only when some are."""
    path = ws / "journal.tsv"
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) < 6 or parts[0] != "v1":
            continue
        if kinds and parts[3] not in kinds:
            continue
        parts += [""] * (7 - len(parts))
        out.append(Record(float(parts[1]), parts[2], parts[3], [z for z in parts[4].split(",") if z], parts[5],
                          parts[6]))
    return out


def _counted(ws, zone, form):
    """The zone's answers of a form as (right, batch), misses dropped when their batch carries a cancelling tag."""
    cancelled = {r.batch for r in records(ws, Kind.TAG) if Tag(r.value).cancels}
    for r in records(ws, Kind.ANSWER):
        asked, outcome = r.value.split(":")
        right = outcome == Outcome.RIGHT
        if zone in r.zones and asked == form and (right or r.batch not in cancelled):
            yield right, r.batch


def _replay(ws, zone, start):
    """The zone's (tension, run of right answers, batch) at its start, then after each high answer."""
    steps = [(Tension(start), 0, None)]
    for right, batch in _counted(ws, zone, Form.HIGH):
        step, run, _ = steps[-1]
        steps.append((*step.graded(right, run), batch))
    return steps


def moves_to_taut(ws, batches):
    """How many times a counted high miss in one of the batches sent a zone to taut from a looser step."""
    zones = {z for r in records(ws, Kind.ANSWER) for z in r.zones}
    return sum(before is not Tension.TAUT and after is Tension.TAUT and batch in batches
               for zone in zones
               for (before, _, _), (after, _, batch) in pairwise(_replay(ws, zone, _start(ws, zone))))


def tension(ws, zone, start):
    return _replay(ws, zone, start)[-1][0]


def streak(ws, zone):
    return _replay(ws, zone, _start(ws, zone))[-1][1]


def dive_rate(ws, zone):
    rate, run = DIVE_START, 0
    for right, _ in _counted(ws, zone, Form.DIVE):
        if not right:
            rate, run = min(rate * 2, DIVE_CAP), 0
        else:
            run += 1
            if run == 3:
                rate, run = DIVE_START, 0
    return rate


def skipped(ws, zone):
    mine = [r for r in records(ws, Kind.BATCH, Kind.SKIP) if zone in r.zones]
    return bool(mine) and mine[-1].kind == Kind.SKIP


def bypassed_in_a_row(ws):
    """How many of the repo's last batches were bypassed, with none answered or skipped since."""
    last_first = reversed(records(ws, *ROPED))
    return sum(1 for _ in takewhile(lambda r: r.kind == Kind.BYPASS, last_first))


def starts(ws):
    """The tension each zone started at, the first record winning."""
    steps = {}
    for r in records(ws, Kind.START):
        for word in filter(None, r.words.split(",")):
            zone, _, step = word.rpartition("=")
            steps.setdefault(zone, Tension(step))
    return steps


def started(ws, zone):
    return starts(ws).get(zone)


def _start(ws, zone):
    return started(ws, zone) or Tension.NORMAL


def caught(ws, since):
    return sum(r.value == Tag.RETRY_BATCH and r.epoch >= since for r in records(ws, Kind.TAG))
