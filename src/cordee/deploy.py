"""Turns the rope on or off in one repo and its worktrees. The journal stays either way."""
import os

from cordee import git, workspace


def repo(argv, command):
    """The repo of the path given, else of the current folder; None, said to the human, out of any."""
    place = argv[0] if argv else os.getcwd()
    top = git.enclosing(place) if os.path.isdir(place) else None
    if top is None:
        print(f"Not in a git repo: {place}. Run cordee {command} from the repo, or pass the path of the repo.")
    return top


def turn_on(top):
    workspace.turn_on(top)
    print(f"Cordee is on in {top}.")


def deploy(argv):
    top = repo(argv, "deploy")
    if top is None:
        return 1
    turn_on(top)
    return 0


def undeploy(argv):
    top = repo(argv, "undeploy")
    if top is None:
        return 1
    workspace.turn_off(top)
    ws = workspace.path(top)
    # Left there, it would count as a skip once the repo is deployed again.
    (ws / "pending.json").unlink(missing_ok=True)
    print(f"Cordee is off in {top}, and on in your other repos. To turn it back on: cordee deploy.")
    print(f"Its journal stays in {ws}: delete that folder if you do not want it.")
    return 0
