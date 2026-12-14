import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORDEE = ROOT / "bin" / "cordee"


def env(tmp):
    """An environment that never reads the user's git config or hooks."""
    home = Path(tmp) / "home"
    home.mkdir(exist_ok=True)
    return dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", HOME=str(home),
                CORDEE_HOME=str(home / ".cordee"))


def repo(tmp):
    path = Path(tmp) / "repo"
    path.mkdir()
    for args in (["init", "-q"], ["config", "user.email", "dev@example.com"], ["config", "user.name", "Dev"]):
        subprocess.run(["git", *args], cwd=path, env=env(tmp), check=True)
    return path


def run(repo, *args, input=None):
    return subprocess.run([str(CORDEE), *args], cwd=repo, env=env(repo.parent), input=input, capture_output=True,
                          text=True)
