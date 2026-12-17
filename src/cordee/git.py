"""git calls."""
import subprocess
import sys
from pathlib import Path


def run(*args, cwd=None, check=True, allow=(0,)):
    """git's output without its last newline. A status outside allow exits with it when check, else gives None."""
    # Paths with accents print as they are, not as quoted octal escapes.
    result = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, stdout=subprocess.PIPE,
                            stderr=None if check else subprocess.DEVNULL)
    if result.returncode not in allow:
        if check:
            sys.exit(result.returncode)
        return None
    return result.stdout.decode(errors="replace").removesuffix("\n")


def toplevel(cwd=None):
    return run("rev-parse", "--show-toplevel", cwd=cwd)


def exclude(name, top):
    """Keeps a file at the repo's root out of git, in this clone only."""
    if run("check-ignore", "-q", name, cwd=top, check=False) is not None:
        return
    # A worktree has no info/exclude of its own: git-path gives the main clone's.
    path = Path(top, run("rev-parse", "--git-path", "info/exclude", cwd=top))
    path.parent.mkdir(exist_ok=True)
    with open(path, "a+b") as handle:
        handle.seek(0)
        text = handle.read()
        newline = b"\n" if text and not text.endswith(b"\n") else b""
        handle.write(newline + f"/{name}\n".encode())


def user_email():
    return run("config", "user.email", check=False) or ""
