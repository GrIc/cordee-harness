"""Claude Code keeps a JSONL log per session under the repo's path, and one per sub-agent next to a .meta.json."""
import glob
import json
import os
import re
from collections import Counter

from harness.logs import MCP, REVIEW, SKILLS, Call, entries, epoch

# Anthropic's price ratios, in input tokens: a cache read costs a tenth, a cache write 1.25 (2 when kept an hour),
# an output token 5.
READ, WRITE, WRITE_HOUR, OUTPUT = 0.1, 1.25, 2, 5
# The token counts of a reply's usage.
TOKENS = {"input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"}
# Text runs about 3.5 characters a token; an image about 1600 tokens.
CHARS_PER_TOKEN, IMAGE = 3.5, 1600

NAME = "Claude Code"
PRICES = f"cache read x{READ}, cache write x{WRITE} or x{WRITE_HOUR}, output x{OUTPUT}"


def usage(repo, start, end):
    seen = set()
    for path, role in logs(repo):
        # Written before the window, a log holds no reply in it; calls reads them all, for the servers called before.
        if os.path.getmtime(path) < start:
            continue
        for entry in entries(path):
            message = entry.get("message") or {}
            if reply(message, seen) and start < epoch(entry["timestamp"]) <= end:
                use = message["usage"]
                yield role, message["model"], {
                    "input": use.get("input_tokens", 0),
                    "output": use.get("output_tokens", 0),
                    "cache_read": use.get("cache_read_input_tokens", 0),
                    "cache_write": use.get("cache_creation_input_tokens", 0),
                }


def logs(repo):
    """Each log of a repo with its role: the session is the writer, a sub-agent whose description names a review or a
    quiz is the reviewer."""
    home = os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude"))
    folder = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", repo))
    for path in sorted(glob.glob(f"{glob.escape(folder)}/*.jsonl")) + sorted(
            glob.glob(f"{glob.escape(folder)}/*/subagents/*.jsonl")):
        # A session that revives another session's sub-agent links its log, by an absolute path that breaks when the
        # folder moves: the log is read in the session that wrote it.
        if os.path.islink(path):
            continue
        role = "writer"
        if os.path.basename(os.path.dirname(path)) == "subagents":
            meta = read_json(path[: -len(".jsonl")] + ".meta.json")
            role = "reviewer" if REVIEW.search(meta.get("description", "")) else "agent:" + meta.get("agentType", "")
        yield path, role


def calls(repo, start, end, sent):
    """Each reply in the window, from every log of the repo. Adds to sent what is sent along, and, once every log is
    read, which MCP servers and plugins were called, in the window or not."""
    tools = set()
    sent.listings = 0
    for path, role in logs(repo):
        yield from trace(path, role, start, end, sent, tools)
    # Claude Code names a server's tools mcp__<server>__<tool>, its name's other signs turned to "_".
    sent.servers_called.update(name for kind, name in sent.costs if kind == MCP and any(
        tool.startswith(f"mcp__{re.sub(r'[^A-Za-z0-9_-]', '_', name)}__") for tool in tools))


def trace(path, role, start, end, sent, tools):
    """Each reply of a log in the window. Adds to sent.costs what each piece sent along costs: written once, then read
    again with every later call until a compaction drops it."""
    live, pending, names, replies, rank, active = Counter(), Counter(), {}, set(), 0, False
    listed, last = set(), 0
    for entry in entries(path):
        # A log with no entry in the window, empty or resumed without a prompt, owes the window no reply.
        if "timestamp" in entry and start < epoch(entry["timestamp"]) <= end:
            last = epoch(entry["timestamp"])
            if not active:
                active = True
                sent.logs += 1
        attachment = entry.get("attachment") or {}
        if attachment.get("type") == "mcp_instructions_delta":
            listed |= set(attachment.get("addedNames", []))
            listed -= set(attachment.get("removedNames", []))
        if entry.get("subtype") == "compact_boundary":
            live.clear()
        message = entry.get("message") or {}
        if reply(message, replies):
            use = message["usage"]
            write = WRITE_HOUR if (use.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") else WRITE
            if start < epoch(entry["timestamp"]) <= end:
                if not TOKENS.intersection(use):
                    sent.blank += 1
                read = READ * use.get("cache_read_input_tokens", 0)
                for source, size in live.items():
                    sent.costs[source] += READ * size
                for source, size in pending.items():
                    sent.costs[source] += write * size
                context = sum(use.get(f, 0) for f in ["input_tokens", "cache_creation_input_tokens",
                                                       "cache_read_input_tokens"])
                cost = (use.get("input_tokens", 0) + write * use.get("cache_creation_input_tokens", 0) + read
                        + OUTPUT * use.get("output_tokens", 0))
                rank += 1
                yield Call(role, message["model"], context, cost, read, len(replies) == 1, rank)
            live.update(pending)
            pending.clear()
        for source, size in pieces(entry, names, sent, tools):
            pending[source] += size
    # The servers a session lists are what the dev has kept: the session with the latest entry in the window says.
    if role == "writer" and last > sent.latest:
        sent.latest, sent.listed = last, listed


def pieces(entry, names, sent, tools):
    """What an entry sends along with the next calls, other than the conversation, as (source, estimated tokens).
    Notes in tools each tool called, in sent each plugin called and its share of the skill listing."""
    attachment = entry.get("attachment") or {}
    kind = attachment.get("type")
    if kind == "skill_listing":
        sent.listings += 1
        sizes = Counter()
        for line in attachment.get("content", "").splitlines():
            sizes[plugin(line[2:].split(": ")[0])] += len(line)
        # The largest listing a plugin had: a later one may only add skills.
        for name, size in sizes.items():
            sent.plugin_sizes[name] = max(sent.plugin_sizes.get(name, 0), size)
        yield (SKILLS, ""), tokens(attachment.get("content", ""))
    elif kind == "hook_additional_context":
        yield ("hook", attachment.get("hookEvent")), tokens(str(attachment.get("content", "")))
    elif kind == "mcp_instructions_delta":
        for name, block in zip(attachment.get("addedNames", []), attachment.get("addedBlocks", [])):
            yield (MCP, name), tokens(block)
    elif kind in ("instructions", "nested_memory"):
        yield ("memory files (CLAUDE.md, AGENTS.md)", ""), tokens(json.dumps(attachment))
    content = (entry.get("message") or {}).get("content")
    for block in content if isinstance(content, list) else []:
        if block.get("type") == "tool_use":
            names[block["id"]] = block["name"]
            tools.add(block["name"])
            if block["name"] == "Skill":
                sent.plugins_called.add(plugin((block.get("input") or {}).get("skill", "")))
        elif block.get("type") == "tool_result":
            # One line per MCP server, not per tool.
            name = re.sub(r"^(mcp__[^_]+(?:_[^_]+)*?)__.*", r"\1", names.get(block.get("tool_use_id"), "?"))
            yield ("tool results", name), tokens(block.get("content"))


def plugin(skill):
    """code-review for code-review:review; a skill of no plugin is its own."""
    return skill.split(":")[0]


def tokens(content):
    if isinstance(content, list):
        return sum(IMAGE if part.get("type") == "image" else tokens(part.get("text", "")) for part in content)
    return len(content or "") / CHARS_PER_TOKEN


def reply(message, seen):
    """Whether a message is a model reply not yet seen: a reply is logged once per content block, with one usage."""
    if "usage" not in message or message.get("id") in seen or message.get("model") == "<synthetic>":
        return False
    seen.add(message.get("id"))
    return True


def read_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as file:
        return json.load(file)
