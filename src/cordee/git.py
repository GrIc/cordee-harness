"""git calls."""
import os
import subprocess
import sys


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


def enclosing(folder):
    """The repo the folder is in, None out of any."""
    return run("rev-parse", "--show-toplevel", cwd=folder, check=False)


def common_dir(top):
    """The git folder that a repo and all its worktrees share."""
    return os.path.realpath(os.path.join(top, run("rev-parse", "--git-common-dir", cwd=top)))


def user_email():
    return run("config", "user.email", check=False) or ""
