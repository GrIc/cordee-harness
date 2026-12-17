import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
CORDEE = ROOT / "bin" / "cordee"
# A reviewer's draft for a human who writes in French; {path} is the file of the batch.
DRAFT = """# Arrondi des factures

Le chargeur lit `x.py`, puis arrondit.

```mermaid
flowchart LR
  A --> B
```

Zone a/b : normal [---] (0/3 avant slack)

Cochez une case par question, enregistrez, puis lancez `cordee rope check`.

## 1. high: What happens when the file is missing?
See {path}:1-3
Hint: read the loader
- [x] It starts empty
- [ ] It crashes
- [ ] It retries
- [ ] Je ne sais pas

## 2. dive: What does f return for 0?
See {path}:2-2
Hint: the early return
- [x] 1
- [ ] 0
- [ ] None
- [ ] Je ne sais pas
"""


def env(tmp):
    """An environment that never reads the user's git config or hooks."""
    home = Path(tmp) / "home"
    home.mkdir(exist_ok=True)
    # Path.home() reads USERPROFILE on Windows.
    return dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", HOME=str(home),
                USERPROFILE=str(home), CORDEE_HOME=str(home / ".cordee"), PYTHONUTF8="1")


def repo(tmp):
    path = Path(tmp) / "repo"
    path.mkdir()
    for args in (["init", "-q"], ["config", "user.email", "dev@example.com"], ["config", "user.name", "Dev"]):
        subprocess.run(["git", *args], cwd=path, env=env(tmp), check=True)
    return path


def run(repo, *args, input=""):
    return subprocess.run([sys.executable, "-X", "utf8", str(CORDEE), *args], cwd=repo, env=env(repo.parent),
                          input=input, capture_output=True, encoding="utf-8")


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, env=env(repo.parent), check=True, capture_output=True,
                          text=True).stdout


def commit(repo, files, message="change"):
    """Writes the files ({path: text}) and commits them."""
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


class RepoTest(unittest.TestCase):
    """A test in a fresh repo, with this process's environment isolated from the user's git and home."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = repo(self.tmp.name)
        patch = mock.patch.dict(os.environ, env(self.tmp.name))
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(self.tmp.cleanup)
