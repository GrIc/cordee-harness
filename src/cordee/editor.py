"""Open a file in the editor the human already uses, without waiting for it."""
import os
import shutil
import subprocess


def command(env):
    if env.get("CORDEE_EDITOR"):
        return env["CORDEE_EDITOR"].split()
    if env.get("TERM_PROGRAM") == "vscode":
        return ["code", "-r"]
    if "JetBrains" in env.get("TERMINAL_EMULATOR", ""):
        return ["idea"]
    other = env.get("VISUAL") or env.get("EDITOR")
    return other.split() if other else None


def open_file(path, env=None):
    argv = command(os.environ if env is None else env)
    if argv is None:
        print(path)
        return
    # On Windows, Popen finds code.exe but not code.cmd, which is what VS Code puts on the PATH.
    argv[0] = shutil.which(argv[0]) or argv[0]
    try:
        subprocess.Popen([*argv, str(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        print(path)
