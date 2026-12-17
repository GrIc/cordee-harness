"""The progress shown to the human: a header with the questions and the state lines after the answers."""
from cordee import journal
from cordee.model import Tension


def header(ws, zones, starts):
    tension = {zone: journal.tension(ws, zone, starts[zone]) for zone in zones}
    worst = Tension.strictest(tension.values())
    zone = next(z for z in zones if tension[z] is worst)
    above = worst.looser
    if above is worst:
        bar, note = "###", "top step"
    else:
        run = journal.streak(ws, zone)
        bar = "#" * run + "-" * (3 - run)
        note = f"{run}/3 before {above}, budget {above.max_zones} zones"
    at_slack = sum(journal.tension(ws, z, start) is Tension.SLACK for z, start in starts.items())
    return f"Zone {zone}: {worst} [{bar}] ({note}) | Repo: {at_slack}/{len(starts)} zones at slack"


def after(before, after, caught):
    lines = [f"{zone} is now {step}{step.caveat}." for zone, step in after.items() if before.get(zone) != step]
    if caught:
        lines.append(f"Agent errors caught this month: {caught}.")
    return lines
