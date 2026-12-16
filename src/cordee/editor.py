"""Open a file in the editor the human already uses, without waiting for it."""
import os
import shutil
import subprocess


def picked(env):
    if env.get("CORDEE_EDITOR"):
        return env["CORDEE_EDITOR"].split()
    if env.get("TERM_PROGRAM") == "vscode":
        return ["code", "-r"]
    if "JetBrains" in env.get("TERMINAL_EMULATOR", ""):
        return ["idea"]
    return None


def fallback(env):
    """$VISUAL or $EDITOR when nothing tells the editor in use. It may be a terminal editor, which cannot open
    without the human's terminal."""
    return None if picked(env) else env.get("VISUAL") or env.get("EDITOR")


def command(env):
    other = fallback(env)
    return picked(env) or (other.split() if other else None)


def open_file(path, env=None):
    argv = command(os.environ if env is None else env)
    if argv is None:
        return
    # On Windows, Popen finds code.exe but not code.cmd, which is what VS Code puts on the PATH.
    argv[0] = shutil.which(argv[0]) or argv[0]
    try:
        subprocess.Popen([*argv, str(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass
