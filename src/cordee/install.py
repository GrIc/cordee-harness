"""Links the command and the agent skill into the home folder."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
# Claude Code reads ~/.claude/skills; Codex reads ~/.agents/skills (its ~/.codex/skills is deprecated).
SKILL_DIRS = (".claude/skills", ".agents/skills")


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
    found = [home / folder for folder in SKILL_DIRS if (home / folder).is_dir()]
    for folder in found:
        done = link(ROOT / "skills" / "rope", folder / "rope") and done
    if not found:
        print(f"No skill folder among ~/{', ~/'.join(SKILL_DIRS)}: create the one your agent reads, "
              "then run cordee install again.")
    if str(bin_dir) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Add {bin_dir} to your PATH.")
    return 0 if done else 1
