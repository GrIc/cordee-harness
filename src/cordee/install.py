"""Links the command and the agent skill into the home folder."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
# Each skill folder, and the home folders that show an agent reading it is installed. Codex, opencode and Cursor all
# read ~/.agents/skills, so one link serves them. Copilot in VS Code reads only ~/.copilot/skills, which its CLI reads
# too. The Antigravity CLI (agy) reads ~/.gemini/config/skills, shared with the Antigravity app; ~/.gemini alone would
# also mean Gemini CLI, which does not read it.
SKILL_DIRS = {
    ".claude/skills": (".claude",),
    ".agents/skills": (".agents/skills", ".codex", ".config/opencode", ".cursor"),
    ".copilot/skills": (".copilot",),
    ".gemini/config/skills": (".gemini/config", ".gemini/antigravity", ".gemini/antigravity-cli"),
}


def link(target, place):
    if place.exists() and not place.is_symlink():
        print(f"{place} is not a link: move it away, then run cordee install again.")
        return False
    if place.is_symlink():
        place.unlink()
    place.symlink_to(target)
    print(f"Linked {place}")
    return True


def main(argv):
    home = Path.home()
    bin_dir = home / ".local" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    done = link(ROOT / "bin" / "cordee", bin_dir / "cordee")
    found = [home / folder for folder, signs in SKILL_DIRS.items() if any((home / sign).is_dir() for sign in signs)]
    for folder in found:
        folder.mkdir(parents=True, exist_ok=True)
        done = link(ROOT / "skills" / "rope", folder / "rope") and done
    if not found:
        print("No agent found (Claude Code, Codex, Copilot, opencode, Cursor or agy): install one, "
              "then run cordee install again.")
    if str(bin_dir) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Add {bin_dir} to your PATH.")
    return 0 if done else 1
