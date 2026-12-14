"""Zones of the code, and whether the dev already delivered code there."""
from cordee import git, paths


def zone_of(path, depth):
    """The first depth folders of a path; "." for a file at the root."""
    folders = path.split("/")[:-1]
    return "/".join(folders[:depth]) or "."


def of_change(change, depth):
    return sorted({zone_of(path, depth) for path in change.files})


def familiar(top, zone, email, cfg):
    """Whether the dev committed code in the zone: docs, locks and tests do not make one familiar with it."""
    log = git.run("log", "--no-merges", "--format=%x00%aE", "--name-only", "--", ":/" if zone == "." else f"{zone}/",
                  cwd=top, check=False) or ""
    for entry in log.split("\0")[1:]:
        author, *files = entry.strip("\n").split("\n")
        if author.lower() != email.lower():
            continue
        if any(zone_of(path, cfg.zone_depth) == zone and not (paths.is_doc(path, cfg) or paths.is_lock(path)
                                                              or paths.is_test(path)) for path in files if path):
            return True
    return False
