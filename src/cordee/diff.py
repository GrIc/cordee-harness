"""The batch: what the working tree changes from HEAD, new files included."""
import hashlib
import re
from dataclasses import dataclass

from cordee import git, paths
from cordee.workspace import Config

# The tree git compares to before the first commit.
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
CHUNK_RE = re.compile(r"(?m)^diff --git ")
HUNK_RE = re.compile(r"(?m)^@@ -\S+ \+(\d+)(?:,(\d+))? @@")
DELETED_RE = re.compile(r"(?m)^deleted file mode ")


@dataclass
class Hunk:
    path: str
    start: int
    end: int


@dataclass
class Change:
    files: list[str]
    hunks: list[Hunk]
    lines: dict[str, int]
    code_lines: int
    whitespace_only: bool
    renames_only: bool
    binary: list[str]


def head(top):
    """The commit HEAD names, None before the first commit."""
    return git.run("rev-parse", "--verify", "-q", "HEAD", cwd=top, check=False)


def base(top):
    return "HEAD" if head(top) else EMPTY_TREE


def untracked(top):
    return [path for path in git.run("ls-files", "--others", "--exclude-standard", "-z", cwd=top).split("\0") if path]


def text(top):
    """The batch as one diff, without context lines."""
    # Pinned so the user's diff settings (noprefix, mnemonicPrefix, interHunkContext) do not change what measure parses.
    options = ["--no-color", "--no-ext-diff", "-U0", "--inter-hunk-context=0", "--src-prefix=a/",
               "--dst-prefix=b/"]
    parts = [git.run("diff", *options, "--no-renames", base(top), cwd=top)]
    # git diff exits with 1 when the files differ, which they always do against /dev/null.
    parts += [git.run("diff", *options, "--no-index", "--", "/dev/null", path, cwd=top, allow=(0, 1))
              for path in untracked(top)]
    return "\n".join(part for part in parts if part)


def batch_id(top):
    return hashlib.sha1(text(top).encode()).hexdigest()[:12]


def _record_stat(added, deleted, path, counts, binary):
    if added == "-":
        binary.append(path)
    else:
        counts[path] = int(added) + int(deleted)


def _numstat(top, refs, new_files):
    counts, binary = {}, []
    out = git.run("diff", "--no-ext-diff", "--numstat", "-z", "--no-renames", *refs, cwd=top)
    for entry in out.split("\0"):
        if entry:
            added, deleted, path = entry.split("\t", 2)
            _record_stat(added, deleted, path, counts, binary)
    for path in new_files:
        # --no-index exits with 1 when files differ and prints the paths after a NUL, so read the counts only.
        entry = git.run("diff", "--no-ext-diff", "--no-index", "--numstat", "-z", "--", "/dev/null", path,
                        cwd=top, allow=(0, 1))
        added, deleted = entry.split("\t", 2)[:2]
        _record_stat(added, deleted, path, counts, binary)
    return counts, binary


def _hunk(path, match):
    start, count = int(match.group(1)), int(match.group(2) or 1)
    first = max(start, 1)
    # A hunk that only deletes sits at the line before it.
    return Hunk(path, first, first if count == 0 else start + count - 1)


def _chunk_hunks(chunk):
    first, _, rest = chunk.partition("\n")
    header = rest.split("\n@@ ", 1)[0]
    if DELETED_RE.search(header):
        # No line of a deleted file is left to cite for a dive.
        return []
    # Without renames both sides name the same path, so its length tells where it ends, spaces and all.
    names = first.removeprefix("a/")
    path = names[:(len(names) - 3) // 2]
    return [_hunk(path, match) for match in HUNK_RE.finditer(chunk)]


def _hunks(patch):
    return [hunk for chunk in CHUNK_RE.split(patch)[1:] for hunk in _chunk_hunks(chunk)]


def _is_code(path, cfg):
    return not (paths.is_doc(path, cfg) or paths.is_lock(path) or paths.is_test(path))


def measure(top, cfg=None):
    return _change(top, cfg or Config(), [base(top)], untracked(top), _hunks(text(top)))


def committed(top, parent, commit, cfg):
    """What a commit changes from its parent, without the hunks: no dive is drawn in it."""
    return _change(top, cfg, [parent, commit], [], [])


def _change(top, cfg, refs, new_files, hunks):
    counts, binary = _numstat(top, refs, new_files)
    files = sorted([*counts, *binary])
    code = sum(n for path, n in counts.items() if _is_code(path, cfg))
    changed = bool(files)
    ignoring_blanks = git.run("diff", "--no-color", "--no-ext-diff", "-w", "--ignore-blank-lines", *refs, cwd=top)
    statuses = [status for status in git.run("diff", "--name-status", "-z", "-M100%", *refs, cwd=top).split("\0")
                if re.fullmatch(r"[A-Z]\d*", status)]
    return Change(files=files, hunks=hunks, lines=counts, code_lines=code,
                  whitespace_only=changed and not new_files and "\n@@ " not in f"\n{ignoring_blanks}",
                  renames_only=changed and not new_files and bool(statuses) and all(s == "R100" for s in statuses),
                  binary=sorted(binary))
