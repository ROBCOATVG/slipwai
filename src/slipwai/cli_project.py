"""`slipwai project delete`: a project deleted, so it can be started again — the Project tab's delete, typed.

The same rules as the board's (`project_removal.py`): a folder with a `project.json`, or on a hosted machine a
project in its projects folder; its name typed to confirm, asked for here where there is a terminal and given
as `--confirm <name>` where there is not; refused while anything still runs in it, saying what. A board that
has this project open forgets it as soon as it next looks, because the folder is gone.
"""
from __future__ import annotations

import argparse
import sys

from .assets import this_command
from .errors import refuse
from .project_removal import Busy, delete, named, target

VERBS = ("delete",)


def project_main(argv: list[str]) -> None:
    prog = f"{this_command()} project"
    parser = argparse.ArgumentParser(
        prog=prog, description="Delete a project, so the same project can be started again from nothing",
        epilog="Its folder goes, with the worktrees git made for it beside the folder. A repository it was "
               "pushed to is not touched. Nothing is deleted while the fleet, a step or Try it still runs there.")
    parser.add_argument("verb", choices=VERBS)
    parser.add_argument("project", nargs="?", default=".",
                        help="the project's folder (default: this one); on a hosted machine, its name will do")
    parser.add_argument("--confirm", default=None, metavar="<name>",
                        help="the project's name, to delete without being asked for it")
    parsed = parser.parse_args(argv)
    try:
        root = target(named(parsed.project))
        typed = parsed.confirm
        if typed is None:
            if not sys.stdin.isatty():
                refuse(prog, f"nothing is deleted without its name: `{prog} delete {parsed.project} "
                             f"--confirm {root.name}`")
            typed = input(f"This deletes {root} and cannot be undone. Type {root.name} to delete it: ")
        print(delete(root, typed))
    except (ValueError, OSError, Busy) as refused:
        refuse(prog, refused)
