"""Zones of the code, and whether the dev already delivered code there."""
from cordee import git, paths


def zone_of(path, depth):
    """The first depth folders of a path; "." for a file at the root."""
    folders = path.split("/")[:-1]
    return "/".join(folders[:depth]) or "."


def is_code(path, cfg):
    """A sensitive file counts as code, even in Markdown: it steers the agents, so its zone and hunks deserve
    questions."""
    return paths.is_sensitive(path, cfg) or not (paths.is_doc(path, cfg) or paths.is_lock(path)
                                                 or paths.is_test(path))


def of_change(change, cfg):
    """The zones of the batch's code: a zone of tests or docs alone would never become familiar."""
    code = [path for path in change.files if is_code(path, cfg)] or change.files
    return sorted({zone_of(path, cfg.zone_depth) for path in code})


def familiar(top, zone, email, cfg):
    """Whether the dev committed code in the zone: docs, locks and tests do not make one familiar with it."""
    # --author is a regular expression on "Name <email>": as a fixed string with its brackets, it is the email alone,
    # whatever its case. log.showSignature would print gpg's lines among the file names.
    log = git.run("log", "--no-merges", "--no-show-signature", "--fixed-strings", "--regexp-ignore-case",
                  f"--author=<{email}>", "--format=", "--name-only", "--",
                  ":/" if zone == "." else f"{zone}/", cwd=top, check=False) or ""
    return any(zone_of(path, cfg.zone_depth) == zone and is_code(path, cfg) for path in log.split("\n") if path)
