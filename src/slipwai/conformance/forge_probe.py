"""The forge checks that need the package imported, run in an interpreter of their own.

`python -m slipwai.conformance.forge_probe <package> <name> <report>` imports the package's module, reads
`FORGE`, and writes `{"findings": {check: [line, …]}, "not_run": {check: reason}, "script": <path>}` to
`<report>`, where `script` is the package file a project's `scripts/forge.py` comes from, so the parent can
run the contract against it without importing anything itself. It exits 0 whatever it found.

In a child for the reason every probe is: importing a package runs its code, and a suite that ran it in its
own process would be one whose verdict a package could change. Nothing it prints is the report.
"""
from __future__ import annotations

import ast
import importlib
import json
import signal
import sys
from pathlib import Path
from typing import Any

from ..forge_protocol import FORGE_SCRIPT, SCRIPTS, Forge, faults

#: Why `scripts` was not read: the package did not import, so there is no `FORGE` to ask.
UNLOADED = "the package did not load, so nothing it answers can be read"


def module_of(name: str) -> str:
    """The module a forge package's `FORGE` is imported from, derived from its name as every kind's is."""
    return f"slipwai_forge_{name.replace('-', '_')}"


def imported(package: Path, name: str) -> tuple[Forge | None, list[str]]:
    """The package's `FORGE`, or the one line saying why it could not be read."""
    module = module_of(name)
    sys.path.insert(0, str(package))
    try:
        found = importlib.import_module(module)
    except BaseException as error:  # whatever a package's import raises is a finding, never a traceback
        return None, [f"{module} could not be imported: {type(error).__name__}: {error}"]
    forge = getattr(found, "FORGE", None)
    if forge is None:
        return None, [f"{module} has no FORGE. A forge package exports one, as a target exports its TARGET"]
    if not isinstance(forge, Forge):
        return None, [f"{module}'s FORGE is a {type(forge).__name__}, not a Forge. Import it from "
                      f"`slipwai.forge_protocol`, which is the one the keel reads"]
    if forge.name != name:
        return None, [f"{module}'s FORGE is called {forge.name} and its forge.json names {name}. The two are one "
                      f"thing: a project records the forge by that name"]
    return forge, []


def stdlib_faults(script: Path) -> list[str]:
    """What keeps `forge.py` from running inside a project: an import outside the standard library, or a read
    of `/dev/tty`, which Windows under Git Bash has not got (D8)."""
    try:
        tree = ast.parse(script.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError) as error:
        return [f"{FORGE_SCRIPT} does not parse: {error}"]
    found: list[str] = []
    for node in ast.walk(tree):
        names = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                 else [node.module] if isinstance(node, ast.ImportFrom) and not node.level and node.module else [])
        found += [f"{FORGE_SCRIPT} imports {name}, which is not the standard library: it runs inside a project, "
                  f"where nothing but Python is installed" for name in names
                  if name.split(".")[0] not in sys.stdlib_module_names and name.split(".")[0] != "__future__"]
        if isinstance(node, ast.Constant) and node.value == "/dev/tty":
            found.append(f"{FORGE_SCRIPT} reads /dev/tty, which Windows under Git Bash has not got: take a secret "
                         f"on standard input")
    return found


def scripts_findings(package: Path, forge: Forge) -> tuple[list[str], str | None]:
    """Every file `scripts` names that the package does not ship, and the shipped `forge.py`, held to D8."""
    scripts: Any = forge.answers.get(SCRIPTS, {})
    if not isinstance(scripts, dict):
        return [], None
    found = [f"{where} names {source}, which this package does not ship" for where, source in scripts.items()
             if isinstance(source, str) and not (package / source).is_file()]
    source = scripts.get(FORGE_SCRIPT)
    if not isinstance(source, str) or not (package / source).is_file():
        return found, None
    return found + stdlib_faults(package / source), str(package / source)


def probe(package: Path, name: str) -> dict[str, Any]:
    """The two checks that need the package imported: what its `FORGE` answers, and what it ships."""
    forge, refused = imported(package, name)
    if forge is None:
        return {"findings": {"protocol": refused}, "not_run": {"scripts": UNLOADED}, "script": None}
    shipped, script = scripts_findings(package, forge)
    return {"findings": {"protocol": faults(forge), "scripts": shipped}, "not_run": {}, "script": script}


def main(argv: list[str]) -> int:
    signal.signal(signal.SIGTERM, lambda _number, _frame: sys.exit(128 + signal.SIGTERM))
    package, name, destination = Path(argv[0]), argv[1], Path(argv[2])
    destination.write_text(json.dumps(probe(package.absolute(), name)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
