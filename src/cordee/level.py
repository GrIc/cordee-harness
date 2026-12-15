"""The level of a batch, from its diff and the journal, and the budget it is measured against."""
from dataclasses import dataclass

from cordee import paths

BUDGET = {"slack": (4, 1), "normal": (2, 1), "taut": (1, 0)}
ORDER = ["slack", "normal", "taut"]
MAX_CODE_LINES = 400
MICRO_LINES = 5


@dataclass
class Context:
    tension: dict[str, str]
    familiar: dict[str, bool]
    sensitive: list[str]
    kept: bool
    dive: bool


def strictest(tensions):
    return max(tensions, key=ORDER.index)


def over_budget(change, zones, ctx):
    tension = strictest([ctx.tension[zone] for zone in zones])
    max_zones, max_unfamiliar = BUDGET[tension]
    reasons = []
    if len(zones) > max_zones:
        reasons.append(f"{len(zones)} zones touched, {max_zones} at most at {tension}")
    # The target is the zone the agent was sent to: the harness does not know it, so one unfamiliar zone is free.
    unfamiliar = max(0, sum(1 for zone in zones if not ctx.familiar[zone]) - 1)
    if unfamiliar > max_unfamiliar:
        reasons.append(f"{unfamiliar} unfamiliar zones besides the target, {max_unfamiliar} at most at {tension}")
    if change.code_lines > MAX_CODE_LINES:
        reasons.append(f"{change.code_lines} code lines, tests excluded: past {MAX_CODE_LINES}, split")
    return reasons


def is_l0(change, zones, ctx, cfg):
    if ctx.sensitive:
        return False
    if all(paths.is_doc(path, cfg) or paths.is_lock(path) for path in change.files):
        return True
    if change.whitespace_only or change.renames_only:
        return True
    if len(change.files) != 1 or change.lines.get(change.files[0], 0) > MICRO_LINES:
        return False
    zone = zones[0]
    return ctx.familiar[zone] and ctx.tension[zone] == "slack"


def level(change, zones, ctx, cfg):
    if is_l0(change, zones, ctx, cfg):
        return "L0"
    sensitive_code = any(not paths.is_doc(path, cfg) for path in ctx.sensitive)
    if (sensitive_code or not all(ctx.familiar[zone] for zone in zones)
            or any(ctx.tension[zone] == "taut" for zone in zones) or ctx.kept or ctx.dive):
        return "L2"
    return "L1"


def questions(lvl, kept):
    return {"L1": 1, "L2": 2}[lvl] + (1 if kept else 0)
