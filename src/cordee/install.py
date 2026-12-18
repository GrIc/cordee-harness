"""Links the command and the agent skill into the home folder, and takes them away."""
import os
import shutil
import stat
import subprocess
from pathlib import Path

from cordee import deploy, git, workspace

ROOT = Path(__file__).resolve().parent.parent.parent
# Each skill folder, and the home folders that show an agent reading it is installed. Codex, opencode and Cursor all
# read ~/.agents/skills, so one link serves them. Copilot in VS Code reads only ~/.copilot/skills, which its CLI reads
# too. The Antigravity CLI (agy) reads ~/.gemini/config/skills, shared with the Antigravity app; ~/.gemini alone would
# also mean Gemini CLI, which does not read it.
SKILL_DIRS = {
    ".claude/skills": (".claude",),
    ".agents/skills": (".agents/skills", ".codex", ".config/opencode", ".cursor"),
    ".copilot/skills": (".copilot",),
    ".gemini/config/skills": (".gemini/config", ".gemini/antigravity", ".gemini/antigravity-cli"),
}


def link(target, place):
    if place.exists() and not place.is_symlink():
        print(f"{place} is not a link: move it away, then run cordee install again.")
        return False
    if place.is_symlink():
        place.unlink()
    place.symlink_to(target)
    print(f"Linked {place}")
    return True


def cmd_launcher(script):
    lines = ["@rem cordee launcher", "@echo off", "setlocal", f'set "CORDEE={script}"',
             "where py >nul 2>nul && goto py", "where python >nul 2>nul && goto python",
             'python3 -X utf8 "%CORDEE%" %* & exit /b', ":py", 'py -3 -X utf8 "%CORDEE%" %* & exit /b',
             ":python", 'python -X utf8 "%CORDEE%" %* & exit /b']
    # cmd reads a batch file line by line: once cordee uninstall deleted it, a next line would not be found.
    return "\r\n".join(lines) + "\r\n"


def sh_launcher(script):
    # Git Bash's python3 is often the Store stub that only says to install Python, so it comes last.
    return ("#!/bin/sh\n# cordee launcher\n"
            'for python in "py -3" python python3; do\n'
            f'  command -v "${{python%% *}}" >/dev/null 2>&1 && exec $python -X utf8 \'{script.as_posix()}\' "$@"\n'
            "done\n"
            'echo "cordee needs Python 3.10 or later: install it from python.org, then run cordee again." >&2\n'
            "exit 1\n")


def launcher(text, place, encoding):
    """Windows runs neither a shebang nor a symlink made without developer mode, so the command is a small file."""
    if place.exists() and not is_launcher(place):
        print(f"{place} is not ours: move it away, then run cordee install again.")
        return False
    place.write_bytes(text.encode(encoding))
    print(f"Wrote {place}")
    return True


def is_launcher(place):
    return b"cordee launcher" in b"\n".join(place.read_bytes().split(b"\n")[:2])


def is_junction(place):
    return os.name == "nt" and os.lstat(place).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT


def junction(target, place):
    """A junction needs no right on Windows, where a symlink needs developer mode, and it follows the clone."""
    if os.path.lexists(place):
        if not is_junction(place):
            print(f"{place} is not ours: move it away, then run cordee install again.")
            return False
        os.rmdir(place)
    subprocess.run(["cmd", "/c", "mklink", "/J", str(place), str(target)], stdout=subprocess.DEVNULL, check=True)
    print(f"Linked {place}")
    return True


def main(argv):
    home = Path.home()
    bin_dir = home / ".local" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = ROOT / "bin" / "cordee"
    windows = os.name == "nt"
    if windows:
        # cmd reads a .cmd in the OEM code page: an accent in the clone's path must survive.
        done = launcher(cmd_launcher(script), bin_dir / "cordee.cmd", "oem")
        done = launcher(sh_launcher(script), bin_dir / "cordee", "utf-8") and done
    else:
        done = link(script, bin_dir / "cordee")
    found = [home / folder for folder, signs in SKILL_DIRS.items() if any((home / sign).is_dir() for sign in signs)]
    for folder in found:
        folder.mkdir(parents=True, exist_ok=True)
        done = (junction if windows else link)(ROOT / "skills" / "rope", folder / "rope") and done
    if not found:
        print("No agent found (Claude Code, Codex, Copilot, opencode, Cursor or agy): install one, "
              "then run cordee install again.")
    if os.path.normcase(str(bin_dir)) not in map(os.path.normcase, os.environ.get("PATH", "").split(os.pathsep)):
        print(f"Add {bin_dir} to your user PATH, then restart your editor so its terminals see it." if windows
              else f"Add {bin_dir} to your PATH.")
    top = git.enclosing(os.getcwd())
    if top:
        deploy.turn_on(top)
    return 0 if done else 1


def unlink(target, place):
    """Removes a link or junction to this clone, and leaves anything else, a link to another clone included."""
    if not os.path.lexists(place):
        return True
    if not (place.is_symlink() or is_junction(place)) or os.path.realpath(place) != os.path.realpath(target):
        print(f"{place} is not ours: left as it is.")
        return False
    (os.rmdir if is_junction(place) else os.unlink)(place)
    print(f"Removed {place}")
    return True


def drop_launcher(place):
    if not place.exists():
        return True
    if not is_launcher(place):
        print(f"{place} is not ours: left as it is.")
        return False
    place.unlink()
    print(f"Removed {place}")
    return True


def uninstall(argv):
    if argv not in ([], ["--purge"]):
        print("usage: cordee uninstall [--purge]")
        return 1
    home = Path.home()
    bin_dir = home / ".local" / "bin"
    if os.name == "nt":
        done = all([drop_launcher(bin_dir / "cordee.cmd"), drop_launcher(bin_dir / "cordee")])
    else:
        done = unlink(ROOT / "bin" / "cordee", bin_dir / "cordee")
    # Every folder, since an agent may have been removed after install.
    for folder in SKILL_DIRS:
        done = unlink(ROOT / "skills" / "rope", home / folder / "rope") and done
    cordee_home = workspace.home()
    if cordee_home.exists() and argv and agreed(f"Delete {cordee_home}, with the journals, the notes and the repos "
                                                "Cordee left? [y/N] "):
        shutil.rmtree(cordee_home)
        print(f"Deleted {cordee_home}.")
    elif cordee_home.exists():
        print(f"Kept {cordee_home}, with the journals and the notes: delete that folder to erase them.")
    return 0 if done else 1


def agreed(question):
    """Only the human says yes: an agent running the command without a terminal gets a no."""
    try:
        return input(question).strip().lower() in ("y", "yes")
    except EOFError:
        print()
        return False
