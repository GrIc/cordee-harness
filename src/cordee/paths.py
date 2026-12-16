"""What kind of file a path is: doc, lock, test, sensitive."""
import re

# Files that steer the agents, the CI or the IDE: a change there always deserves a question.
SENSITIVE = [r"(?i)(^|/)(agents|claude|gemini)\.md$", r"^\.agents?/", r"^\.claude/", r"^\.codex/", r"^\.cursor/",
             r"^\.cursorrules$", r"^\.gemini/", r"^\.github/copilot-instructions\.md$",
             r"^\.github/(instructions|prompts|agents|skills)/", r"^\.github/workflows/", r"^\.gitlab-ci\.yml$",
             r"^\.vscode/settings\.json$", r"^opencode\.json$", r"^kilo\.jsonc$"]
DOCS = [r"\.(md|rst|txt)$", r"^docs/"]
LOCKS = [r"\.lock$", r"lock\.json$", r"lock\.yaml$"]
TESTS = [r"(^|/)tests?/", r"(^|/)test_[^/]*$", r"_test\.[^/]+$", r"\.(spec|test)\.[^/]+$"]


def matches(entry, path):
    """An entry of a config list: a regular expression between slashes, a folder for every path under it, else the
    path itself."""
    if re.fullmatch("/.+/", entry):
        return re.search(entry[1:-1], path) is not None
    if entry.endswith("/"):
        return path.startswith(entry)
    return path == entry


def found(patterns, path):
    return any(re.search(pattern, path) for pattern in patterns)


def is_doc(path, cfg):
    return found(DOCS, path) or any(matches(entry, path) for entry in cfg.docs)


def is_lock(path):
    return found(LOCKS, path)


def is_test(path):
    return found(TESTS, path)


def is_sensitive(path, cfg):
    return found(SENSITIVE, path) or any(matches(entry, path) for entry in cfg.sensitive)
