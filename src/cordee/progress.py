"""The progress shown to the human: a header on the quiz and the state lines after grading."""
from cordee import journal, level


def header(ws, zones, starts):
    tension = {zone: journal.tension(ws, zone, starts[zone]) for zone in zones}
    worst = level.strictest(list(tension.values()))
    zone = next(z for z in zones if tension[z] == worst)
    if worst == "slack":
        bar, note = "###", "top step"
    else:
        run = journal.streak(ws, zone)
        bar = "#" * run + "-" * (3 - run)
        above = journal.STEPS[journal.STEPS.index(worst) - 1]
        note = f"{run}/3 before {above}, budget {level.BUDGET[above][0]} zones"
    at_slack = sum(1 for z, start in starts.items() if journal.tension(ws, z, start) == "slack")
    return f"Zone {zone}: {worst} [{bar}] ({note}) | Repo: {at_slack}/{len(starts)} zones at slack"


def after(before, after, caught):
    lines = [f"{zone} is now {step}." for zone, step in after.items() if before.get(zone) != step]
    if caught:
        lines.append(f"Agent errors caught this month: {caught}.")
    return lines
