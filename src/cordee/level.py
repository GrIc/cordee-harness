"""The level of a batch, from its diff and the journal, and the budget it is measured against."""
from dataclasses import dataclass

from cordee import paths
from cordee.model import Level, Tension

MAX_CODE_LINES = 400
MICRO_LINES = 5


@dataclass
class Context:
    tension: dict[str, Tension]
    familiar: dict[str, bool]
    sensitive: list[str]
    kept: bool
    dive: bool


def over_budget(change, zones, ctx):
    tension = Tension.strictest([ctx.tension[zone] for zone in zones])
    reasons = []
    if len(zones) > tension.max_zones:
        reasons.append(f"{len(zones)} zones touched, {tension.max_zones} at most at {tension}")
    # The target is the zone the agent was sent to: the harness does not know it, so one unfamiliar zone is free.
    unfamiliar = max(0, sum(1 for zone in zones if not ctx.familiar[zone]) - 1)
    if unfamiliar > tension.max_unfamiliar:
        reasons.append(f"{unfamiliar} unfamiliar zones besides the target, {tension.max_unfamiliar} at most at "
                       f"{tension}")
    if change.code_lines > MAX_CODE_LINES:
        reasons.append(f"{change.code_lines} code lines, tests excluded: past {MAX_CODE_LINES}, split")
    return reasons


def is_harmless(change, cfg):
    """Without a sensitive file, L0 whatever the zone and its tension."""
    return (all(paths.is_doc(path, cfg) or paths.is_lock(path) for path in change.files)
            or change.whitespace_only or change.renames_only)


def is_l0(change, zones, ctx, cfg):
    if ctx.sensitive:
        return False
    if is_harmless(change, cfg):
        return True
    if len(change.files) != 1 or change.lines.get(change.files[0], 0) > MICRO_LINES:
        return False
    zone = zones[0]
    return ctx.familiar[zone] and ctx.tension[zone] == Tension.SLACK


def level(change, zones, ctx, cfg):
    if is_l0(change, zones, ctx, cfg):
        return Level.L0
    sensitive_code = any(not paths.is_doc(path, cfg) for path in ctx.sensitive)
    if (sensitive_code or not all(ctx.familiar[zone] for zone in zones)
            or any(ctx.tension[zone] == Tension.TAUT for zone in zones) or ctx.kept or ctx.dive):
        return Level.L2
    return Level.L1
