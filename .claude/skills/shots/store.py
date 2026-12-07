"""Where a branch's shots live: ~/.claude/shots/<repo>/<branch>/, shared by shots and pr-shots."""
import subprocess
from pathlib import Path


def _git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def root():
    """The store of the current branch. Exits on a detached HEAD or outside a repo."""
    branch = _git("branch", "--show-current")
    common = _git("rev-parse", "--path-format=absolute", "--git-common-dir")
    if not branch or not common:
        raise SystemExit("shots are stored per branch: run inside a git repo on a branch (not a detached HEAD)")
    return Path.home() / ".claude" / "shots" / Path(common).parent.name / branch.replace("/", "__")
