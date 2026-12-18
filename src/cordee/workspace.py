"""Where the rope keeps a repo's state, out of the repo, and its settings."""
import hashlib
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from cordee import git


@dataclass
class Config:
    zone_depth: int = 2
    sensitive: list[str] = field(default_factory=list)
    docs: list[str] = field(default_factory=list)


def home():
    return Path(os.environ.get("CORDEE_HOME") or Path.home() / ".cordee")


def slug(toplevel):
    """Each worktree has its own: two of them never share a measured batch."""
    real = os.path.realpath(toplevel)
    return f"{os.path.basename(real)}-{hashlib.sha1(real.encode()).hexdigest()[:8]}"


def path(toplevel):
    ws = home() / "workspaces" / slug(toplevel)
    ws.mkdir(parents=True, exist_ok=True)
    return ws


def repos_off():
    """The git folders of the repos Cordee left. Out of the workspaces, so deleting a journal does not bring it back."""
    file = home() / "off.txt"
    return file.read_text(encoding="utf-8").splitlines() if file.is_file() else []


def is_off(top):
    return git.common_dir(top) in repos_off()


def turn_off(top):
    write_off([*repos_off(), git.common_dir(top)])


def turn_on(top):
    write_off(folder for folder in repos_off() if folder != git.common_dir(top))


def write_off(folders):
    home().mkdir(parents=True, exist_ok=True)
    (home() / "off.txt").write_text("".join(f"{folder}\n" for folder in dict.fromkeys(folders)), encoding="utf-8")


def config(ws):
    file = ws / "config.yml"
    lines = file.read_text(encoding="utf-8").split("\n") if file.is_file() else []
    depth = value(lines, "zone-depth")
    if depth is not None and not depth.isdigit():
        sys.exit(f"ERROR {file}: zone-depth is {depth}. Write a whole number, such as 2.")
    return Config(int(depth) if depth else 2, entries(lines, file, "sensitive"), entries(lines, file, "docs"))


def value(lines, key):
    """The value of a flat key: value line, without its quotes or its comment."""
    for line in lines:
        found = re.match(rf"{re.escape(key)}:(.*)", re.sub(r"(^|\s)#.*", "", line))
        if found:
            return found.group(1).strip().strip("\"'") or None
    return None


def entries(lines, where, key):
    """The entries listed under a key, one on the key's line or one per "- " line below it."""
    found, inside = [], False
    for line in lines:
        line = re.sub(r"(^|\s)#.*", "", line)
        if re.match(r"[^\s-]", line):
            inside = line.startswith(f"{key}:")
            entry = line[len(key) + 1:] if inside else ""
        else:
            item = re.match(r"\s*-\s(.*)", line)
            entry = item.group(1) if inside and item else ""
        entry = entry.strip().strip("\"'")
        if entry in ("", "[]"):
            continue
        if entry.startswith("["):
            sys.exit(f"ERROR {where}: {key} is {entry}. Write one entry per line below the key, as \"  - docs/\".")
        if re.fullmatch("/.+/", entry):
            try:
                re.compile(entry[1:-1])
            except re.error as error:
                sys.exit(f"ERROR {where}: {key} lists {entry}, a regular expression that does not compile ({error})."
                         " Fix it, or write a path.")
        found.append(entry)
    return found
