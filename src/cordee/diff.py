"""The batch: what the working tree changes from HEAD, new files included."""
import hashlib
import re
from dataclasses import dataclass

from cordee import git, paths
from cordee.workspace import Config

# The tree git compares to before the first commit.
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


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


def text(top, context=3):
    """The batch as one diff: what the reviewer reads and, without context, what the rope measures."""
    # Pinned so the user's diff settings (noprefix, mnemonicPrefix, interHunkContext) do not change what measure parses.
    options = ["--no-color", "--no-ext-diff", f"-U{context}", "--inter-hunk-context=0", "--src-prefix=a/",
               "--dst-prefix=b/"]
    parts = [git.run("diff", *options, "--no-renames", base(top), cwd=top)]
    # git diff exits with 1 when the files differ, which they always do against /dev/null.
    parts += [git.run("diff", *options, "--no-index", "--", "/dev/null", path, cwd=top, allow=(0, 1))
              for path in untracked(top)]
    return "\n".join(part for part in parts if part)


def batch_id(top):
    return hashlib.sha1(text(top, 0).encode()).hexdigest()[:12]


def measure(top, cfg=None):
    cfg = cfg or Config()
    files, hunks, counts, binary = [], [], {}, []
    path, in_header, gone = None, False, False
    for line in text(top, 0).split("\n"):
        if line.startswith("diff --git a/"):
            # Without renames both sides name the same path, so its length tells where it ends, spaces and all.
            names = line[len("diff --git a/"):]
            path = names[:(len(names) - 3) // 2]
            files.append(path)
            counts[path] = 0
            in_header, gone = True, False
        elif line.startswith("Binary files ") and in_header:
            binary.append(path)
        elif line.startswith("deleted file mode ") and in_header:
            # No line of a deleted file is left to cite for a dive.
            gone = True
        elif line.startswith("@@ "):
            in_header = False
            new = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
            start, count = int(new.group(1)), int(new.group(2) or 1)
            # A hunk that only deletes sits at the line before it.
            if not gone:
                hunks.append(Hunk(path, max(start, 1), max(start, 1) if count == 0 else start + count - 1))
        elif not in_header and line[:1] in ("+", "-") and line[1:].strip():
            counts[path] += 1
    code = sum(n for name, n in counts.items()
               if name not in binary and not (paths.is_doc(name, cfg) or paths.is_lock(name) or paths.is_test(name)))
    changed = bool(files)
    new_files = bool(untracked(top))
    ignoring_blanks = git.run("diff", "--no-color", "--no-ext-diff", "-w", "--ignore-blank-lines", base(top), cwd=top)
    statuses = [status for status in git.run("diff", "--name-status", "-z", "-M100%", base(top), cwd=top).split("\0")
                if re.fullmatch(r"[A-Z]\d*", status)]
    return Change(files=sorted(files), hunks=hunks, lines={name: n for name, n in counts.items() if name not in binary},
                  code_lines=code, whitespace_only=changed and not new_files and "\n@@ " not in f"\n{ignoring_blanks}",
                  renames_only=changed and not new_files and bool(statuses) and all(s == "R100" for s in statuses),
                  binary=sorted(binary))
