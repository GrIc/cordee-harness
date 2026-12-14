"""git calls."""
import subprocess
import sys


def run(*args, cwd=None, check=True):
    """git's output without its last newline. A failure exits with git's status when check, else gives None."""
    # Paths with accents print as they are, not as quoted octal escapes.
    result = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, stdout=subprocess.PIPE,
                            stderr=None if check else subprocess.DEVNULL)
    if result.returncode:
        if check:
            sys.exit(result.returncode)
        return None
    return result.stdout.decode(errors="replace").removesuffix("\n")


def toplevel(cwd=None):
    return run("rev-parse", "--show-toplevel", cwd=cwd)


def user_email():
    return run("config", "user.email", check=False) or ""
