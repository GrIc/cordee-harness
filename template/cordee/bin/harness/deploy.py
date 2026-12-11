"""The mechanical part of a deploy or an upgrade, run from the kit's clone in the repo that gets it."""
import json
import os
import re
import shutil
import sys

from harness import hooks
from harness.doctor import doctor
from harness.git import git, try_git

CI = {"github": ".github/workflows/cordee.yml", "gitlab": ".gitlab-ci.yml"}
KIT_DOCS = ("cordee/WORKFLOW.md", "cordee/GETTING-STARTED.md", "cordee/REFERENCE.md")
MARKER = r"<!-- (?:cordee|sdd-fabrik) -->.*?<!-- /(?:cordee|sdd-fabrik) -->"
STAMP = r"^Deployed from [^\n]*"
CLAUDE_SETTINGS = ".claude/settings.json"
BASH_DENY = (("permission", "bash"), {"git commit*": "deny", "git push*": "deny", "*--no-verify*": "deny"})
# The rules of README.md, Deploy, step 6, under the keys that hold them. Claude Code's file is written in any repo,
# since the template ships CLAUDE.md; another tool's only when the repo already has it.
DENY_RULES = {
    CLAUDE_SETTINGS: (("permissions", "deny"), ["Bash(git commit:*)", "Bash(git push:*)"]),
    "opencode.json": BASH_DENY,
    "kilo.jsonc": BASH_DENY,
    ".vscode/settings.json": (("chat.tools.terminal.autoApprove",),
                              {"/^git (commit|push)\\b/": False, "/--no-verify/": False}),
}
# The values each option takes, None for a whole number. The lists of cordee/config.yml are edited in the file.
OPTIONS = {"forge": tuple(CI), "tokens": ("true", "false"), "batch-lines": None, "risk": ("none", "normal", "high"),
           "review-wait-hours": None, "abandoned-days": None}


def deploy(source, tag, args):
    template = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))
    top = os.path.realpath(git("rev-parse", "--show-toplevel"))
    # Run from the repo's own cordee/bin, or from the kit in the kit, it would delete the very files it copies. Not
    # commonpath: it fails on Windows when the kit's clone is on another drive.
    if os.path.normcase(os.path.join(template, "")).startswith(os.path.normcase(os.path.join(top, ""))):
        sys.exit("deploy copies the kit into this repo, so it runs from the kit's own clone, outside it: clone the kit"
                 " elsewhere, then run bash <clone>/template/cordee/bin/cordee deploy <source> <tag> here.")
    os.chdir(top)
    options = read_options(args)
    forge = options.pop("forge", None) or forge_of(try_git("remote", "get-url", "origin") or "")
    if forge not in CI:
        sys.exit("Cannot tell the forge from origin: ask the human whether it is GitHub or GitLab, then run deploy again"
                 " with --forge github or --forge gitlab.")
    # On a first deploy, a dev at a terminal chooses the settings; an agent, which has none, gives them as options.
    if not os.path.lexists("cordee/config.yml") and sys.stdin.isatty() and sys.stdout.isatty():
        options.update(ask(os.path.join(template, "cordee/config.yml"), options))
    stamp = f"Deployed from {source} {tag}."
    for folder in ("cordee/bin", "cordee/guide"):
        shutil.rmtree(folder, ignore_errors=True)
    merges = {"AGENTS.md": merge_agents, "CLAUDE.md": merge_lines, ".gitattributes": merge_lines,
              ".gitlab-ci.yml": merge_gitlab}
    copied, merged, present = [], [], []
    for folder, folders, names in os.walk(template):
        # A Python run without -B leaves its bytecode in the kit's clone, with the clone's path on that machine.
        folders[:] = [name for name in folders if name != "__pycache__"]
        for name in names:
            path = os.path.relpath(os.path.join(folder, name), template).replace(os.sep, "/")
            if path in CI.values() and path != CI[forge]:
                continue
            if name == ".gitkeep" and os.path.lexists(os.path.dirname(path)):
                continue
            if os.path.lexists(path) and path not in KIT_DOCS:
                if path == "cordee/README.md" and replace_mark(path, STAMP, stamp):
                    copied.append(path)
                # A CLAUDE.md linked to AGENTS.md would write into AGENTS.md.
                elif path in merges and not os.path.islink(path):
                    if merges[path](path, os.path.join(folder, name)):
                        merged.append(path)
                else:
                    present.append(path)
                continue
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            shutil.copy2(os.path.join(folder, name), path)
            if path == "cordee/README.md":
                replace_mark(path, STAMP, stamp)
            copied.append(path)
    unread = []
    for path, (keys, rules) in DENY_RULES.items():
        if path == CLAUDE_SETTINGS or os.path.isfile(path):
            changed = merge_json(path, keys, rules)
            if changed:
                merged.append(path)
            elif changed is None:
                unread.append(path)
    for name, value in options.items():
        write_setting("cordee/config.yml", name, value)
    print(f"Copied {len(copied)} files of Cordee {tag}, with the CI file for {forge}.")
    if merged:
        print(f"Added what Cordee needs to the repo's own {', '.join(merged)}.")
    if ".gitlab-ci.yml" in merged:
        print("In .gitlab-ci.yml, give cordee-audit the rules of the other jobs if they run in merge request pipelines,"
              " and add test to stages if they are listed without it.")
    for path in unread:
        keys, rules = DENY_RULES[path]
        for key in reversed(keys):
            rules = {key: rules}
        print(f"{path} is not plain JSON or holds something else at {'.'.join(keys)}, so it is left as it is: merge"
              f" {json.dumps(rules)} into it, these rules last.")
    if present:
        print("Already in the repo, left as they are:")
        for path in sorted(present):
            print(f"  {path}")
    if options:
        chosen = ", ".join(f"{name} {value}" for name, value in options.items())
        print(f"Settings in cordee/config.yml: {chosen}.")
    status = hooks.install()
    doctor()
    return status


def read_options(args):
    """The options args give, as {name: value}. A wrong one stops deploy, before it copies anything, saying what to
    write."""
    options = {}
    # A last option without its value pairs with an empty one.
    for flag, value in zip(args[::2], args[1::2] + [""]):
        name = flag[2:]
        if not flag.startswith("--") or name not in OPTIONS:
            sys.exit(f"deploy has no option {flag}: it takes "
                     + ", ".join(f"--{name} {'|'.join(values or ['N'])}" for name, values in OPTIONS.items()) + ".")
        problem = wrong_value(value, OPTIONS[name])
        if problem:
            sys.exit(f"--{name} {value}: {problem}, then run deploy again.")
        options[name] = value
    return options


def wrong_value(value, accepted):
    """What to write instead of value when it is not one of accepted, or not a whole number for None."""
    if accepted is None:
        return None if re.fullmatch(r"[0-9]+", value) else "write a whole number"
    return None if value in accepted else "write " + " or ".join(accepted)


def ask(config, given):
    """Asks on the terminal the settings no option gave, Enter keeping the default the kit's config file shows."""
    defaults = dict(re.findall(r"(?m)^# ([a-z-]+): (\S+)\r?$", read(config)))
    answers = {}
    if "tokens" not in given:
        print("Core checks each batch against its contract and its size and asks the quiz, with no network hook."
              " Cockpit and Ledger add what agents spend: a breakdown on this machine, and a monthly total per module"
              " shared on push.")
        scope = reply("Core only (1), or Core + Cockpit and Ledger (2)? [1] ", ("1", "2"), "1")
        answers["tokens"] = "true" if scope == "2" else "false"
    others = [name for name in OPTIONS if name not in ("forge", "tokens", *given)]
    shown = ", ".join(f"{name} {defaults[name]}" for name in others)
    if others and reply(f"Defaults: {shown}. Change them? (y or n) [n] ", ("y", "n"), "n") == "y":
        for name in others:
            choices = f" ({' or '.join(OPTIONS[name])})" if OPTIONS[name] else ""
            answers[name] = reply(f"{name}{choices} [{defaults[name]}]: ", OPTIONS[name], defaults[name])
    return answers


def reply(question, accepted, default):
    """The dev's answer, asked again until wrong_value accepts it; Enter gives the default."""
    while True:
        answer = input(question).strip().lower() or default
        problem = wrong_value(answer, accepted)
        if not problem:
            return answer
        print(problem.capitalize() + ".")


def write_setting(path, name, value):
    """Puts name: value on the line of name in path, set or commented, else at the end. A commented line that already
    shows the value stays, as the default it is."""
    pattern, line = rf"(?m)^(# ?)?{re.escape(name)}:[^\r\n]*", f"{name}: {value}"
    found = re.search(pattern, read(path))
    if not found:
        append(path, line + "\n")
    elif found.group(0) != "# " + line:
        replace_mark(path, pattern, line)


def forge_of(url):
    """github or gitlab when the host of the URL names it, as https://host/..., ssh://user@host/... or user@host:..."""
    host = re.sub(r"^[a-z+]+://", "", url).split("/")[0].split("@")[-1].split(":")[0].lower()
    return next((forge for forge in CI if forge in host), None)


def replace_mark(path, pattern, replacement):
    """Replaces the first match of pattern in path with replacement, and tells whether it found one."""
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8", newline="") as file:
        text = file.read()
    updated, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.DOTALL)
    if not count:
        return False
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(updated)
    return True


def merge_agents(path, kit_path):
    """Updates the kit's block in the repo's AGENTS.md, or adds it at the end, and tells whether the file changed."""
    block, old = re.search(MARKER, read(kit_path), re.DOTALL).group(0), read(path)
    if not replace_mark(path, MARKER, block):
        append(path, "\n" + block + "\n")
    return read(path) != old


def merge_lines(path, kit_path):
    """Adds the lines of the kit's file that the repo's lacks, and tells whether there were any."""
    lines = read(path).splitlines()
    missing = [line for line in read(kit_path).splitlines() if line not in lines]
    if missing:
        append(path, "".join(line + "\n" for line in missing))
    return bool(missing)


def merge_gitlab(path, kit_path):
    """Adds the cordee-audit job at the end of the repo's .gitlab-ci.yml when it lacks one."""
    if re.search(r"^cordee-audit:", read(path), re.MULTILINE):
        return False
    append(path, "\n" + read(kit_path))
    return True


def merge_json(path, keys, rules):
    """Puts the rules last in the object or list at keys of a JSON file, created when missing. Tells whether the file
    changed, or None when it is not plain JSON or holds something else at keys, and then leaves it as it is."""
    text = read(path)
    try:
        data = json.loads(text) if text else {}
    except ValueError:
        return None
    before = json.dumps(data)
    target = data
    for key in keys:
        if not isinstance(target, dict):
            return None
        target = target.setdefault(key, type(rules)() if key == keys[-1] else {})
    if not isinstance(target, type(rules)):
        return None
    if isinstance(rules, list):
        target += [rule for rule in rules if rule not in target]
    else:
        for key, value in rules.items():
            # opencode and Kilo apply the last rule that matches: a rule already there moves to the end.
            target.pop(key, None)
            target[key] = value
    if json.dumps(data) == before:
        return False
    indent = re.search(r"\n([ \t]+)\"", text)
    newline = "\r\n" if "\r\n" in text else "\n"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=newline) as file:
        file.write(json.dumps(data, indent=indent.group(1) if indent else 2, ensure_ascii=False) + "\n")
    return True


def append(path, text):
    """Adds text at the end of path, on a line of its own, with the file's own line ends."""
    old = read(path)
    newline = "\r\n" if "\r\n" in old else "\n"
    if old and not old.endswith("\n"):
        old += newline
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(old + text.replace("\r\n", "\n").replace("\n", newline))


def read(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()
