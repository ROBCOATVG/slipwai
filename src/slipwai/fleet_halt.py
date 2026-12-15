"""Nothing is building: the card that says a fleet has stopped, why where that can be told, and what waits.

One project's machine restarted for a system update. Its merge process went with it, the streams had ended
hours before, and the board went on looking as it had: a person sent feedback, confirmed nothing because
nothing asked, and could not tell that no process was left to build what they would confirm. Nothing here
starts a fleet. It says the fleet is not running and offers the button.

Three states, read from `.slipwai/run/running/` (`found`):

- **died**: the merge process has a pid file and no process. Nobody stopped it — `fleet.py stop` takes the
  file away — so it is said with a warning, with the restart where the machine came up after its last line.
- **finished**: the merge process is alive and every captain left with its own word and a clean exit. Said
  calmly: work confirmed from feedback is carried by the process that is still there.
- anything else is not this card's: a fleet at work, one a person stopped, one never started.
"""
from __future__ import annotations

import contextlib
import functools
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .logs import run_dir
from .page_shell import esc
from .process_alive import alive

TEXT = "text/plain; charset=utf-8"
DIED, FINISHED = "died", "finished"

STYLE = """
#halt .head,#halt .row{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}
#halt .head{justify-content:space-between}
#halt h2{margin:0}
#halt p{margin:10px 0 0;max-width:65ch}
#halt.finished p{color:var(--ink-2)}
#halt ul{margin:10px 0 0;padding:0;list-style:none;display:grid;gap:4px;font-size:.88rem;color:var(--ink-2)}
#halt li::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--brass);
  margin-right:8px;vertical-align:middle}
#halt .row{margin-top:12px}
#halt .streams{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.halt-strip{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between;
  background:var(--brass-soft);color:var(--brass);border-radius:8px;padding:8px 12px;margin:10px 0;font-size:.88rem}
.halt-strip span{min-width:0;flex:1 1 16rem}
"""

SCRIPT = """
// Nothing is building: Start building again and Leave it stopped, wherever on the page they are drawn.
document.addEventListener('click', async event => {
  const at = event.target.closest('button[data-halt]');
  if (!at) return;
  at.disabled = true;
  const answer = await fetch(at.dataset.halt === 'start' ? '/fleet/start' : '/fleet/leave',
    {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'});
  if (!answer.ok) { alert(await answer.text()); at.disabled = false; }
});
"""


@functools.cache
def booted() -> float | None:
    """When this machine last started, as seconds since the epoch; nothing where it will not say."""
    try:
        if sys.platform == "darwin":
            told = subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True, timeout=5,
                                  check=False).stdout
            sec = re.search(r"\bsec = (\d+)", told)
            return float(sec.group(1)) if sec else None
        for line in Path("/proc/stat").read_text(encoding="utf-8").splitlines():
            if line.startswith("btime "):
                return float(line.split()[1])
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return None


def clock(at: float, now: datetime | None = None) -> str:
    """An instant as this machine's clock reads it: `09:44` today, `14 Dec 17:01` on another day."""
    when, today = datetime.fromtimestamp(at), (now or datetime.now()).date()
    return when.strftime("%H:%M") if when.date() == today else f"{when.day} {when.strftime('%b %H:%M')}"


def pid_of(path: Path) -> int:
    try:
        return int(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return 0


def left(path: Path) -> tuple[float, int] | None:
    """When a captain left and with what exit, from the `.exit` file it wrote; nothing where it wrote none."""
    try:
        said = json.loads(path.read_text(encoding="utf-8"))
        when = datetime.strptime(str(said["at"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        return when.timestamp(), int(said.get("code", 0))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def found(root: Path, started: float | None = None) -> dict[str, Any]:
    """Which of this card's states the fleet is in, when it got there, and why where that can be told.

    `started` is when the machine came up, asked of the machine where it is not given.
    """
    place = run_dir(root) / "running"
    master = place / "harbourmaster.pid"
    if not master.is_file():
        return {}
    captains = sorted(place.glob("captain-*.pid"))
    if any(alive(pid_of(one)) for one in captains):
        return {}
    if alive(pid_of(master)):
        ended = {one.stem.removeprefix("captain-"): left(one.with_suffix(".exit")) for one in captains}
        if not ended or any(one is None or one[1] != 0 for one in ended.values()):
            return {}
        times = {name: one[0] for name, one in ended.items() if one is not None}
        return {"state": FINISHED, "at": max(times.values()), "streams": times}
    last = 0.0
    for one in place.glob("*.out"):
        with contextlib.suppress(OSError):
            last = max(last, one.stat().st_mtime)
    up = booted() if started is None else started
    if up and last and up > last:
        return {"state": DIED, "at": up, "restarted": True}
    return {"state": DIED, "at": last or master.stat().st_mtime, "restarted": False}


def owed(root: Path, rows: list[dict[str, str]]) -> list[str]:
    """What is left waiting while nothing builds, each as one line."""
    from .feedback import carried, items  # noqa: PLC0415 — the card reads feedback; feedback never reads this

    said = items(root)
    lines: list[str] = []
    proposed = sum(1 for one in said if one.state == "proposed")
    if proposed:
        lines.append(f"{proposed} feedback proposal{'s wait' if proposed != 1 else ' waits'} for you to confirm")
    held = sum(1 for one in said if one.state == "confirmed" and carried(one, False).startswith("waiting"))
    if held:
        lines.append(f"{held} confirmed feedback item{'s wait' if held != 1 else ' waits'} to become slices")
    undone = sum(1 for row in rows if row.get("state") != "done")
    if undone:
        lines.append(f"{undone} slice{'s are' if undone != 1 else ' is'} not finished")
    return lines


def card(root: Path, rows: list[dict[str, str]], now: datetime | None = None) -> str:
    """The card at the top of the Voyage, or nothing where the fleet is at work or a person stopped it."""
    state = found(root)
    if not state:
        return ""
    at = clock(float(state["at"]), now)
    if state["state"] == FINISHED:
        chips = "".join(f'<span class="chip">{esc(name)} · done {esc(clock(when, now))}</span>'
                        for name, when in sorted(state["streams"].items()))
        return (f'<div class="card finished" id="halt"><div class="head"><h2>Nothing is building</h2>'
                f'<span class="chip">finished {esc(at)}</span></div>'
                "<p>Every stream finished what it had. Work you confirm on the Feedback card is picked up "
                f'without a restart.</p><div class="streams">{chips}</div></div>')
    why = (f"The fleet stopped when this machine restarted at {at}." if state["restarted"]
           else f"The fleet stopped at about {at} without saying why.")
    waits = "".join(f"<li>{esc(line)}</li>" for line in owed(root, rows))
    return (f'<div class="card lacking" id="halt"><div class="head"><h2>Nothing is building</h2>'
            f'<span class="chip" data-state="waiting on you">stopped {esc(at)}</span></div>'
            f"<p>{esc(why)} Nobody stopped it from here, and nothing has started it again.</p>"
            + (f"<ul>{waits}</ul>" if waits else "")
            + '<div class="row"><button type="button" class="go" data-halt="start">Start building again</button>'
              '<button type="button" class="install" data-halt="leave">Leave it stopped</button></div></div>')


def strip(root: Path, building: bool, waiting: bool) -> str:
    """The Feedback card's line while nothing builds and something there waits on a fleet: said beside the
    proposals, because a person confirming one is the person who needs to know."""
    if building or not waiting:
        return ""
    state = found(root)
    when = f" The fleet stopped at {clock(float(state['at']))}." if state.get("state") == DIED else ""
    return ('<div class="halt-strip"><span>Nothing is building, so confirmed items will wait.'
            f'{esc(when)}</span><button type="button" class="install" data-halt="start">Start building again'
            "</button></div>")


def forget(root: Path) -> int:
    """Take away the pid files of processes that are gone, which is what `fleet.py stop` would have left: the
    fleet then reads as stopped by a person, and this card has nothing more to say about it."""
    gone = 0
    for one in sorted((run_dir(root) / "running").glob("*.pid")):
        if not alive(pid_of(one)):
            one.unlink(missing_ok=True)
            gone += 1
    return gone


def route_post(board: Any, where: str, held: dict) -> bool:
    """`/fleet/start` and `/fleet/leave`, the card's two buttons; `False` for anything else."""
    if where not in ("/fleet/start", "/fleet/leave"):
        return False
    from .init_run import cast_off  # noqa: PLC0415 — the bridge's own imports, taken where they are used
    from .trunk_remote import ready_to_sail  # noqa: PLC0415
    from .voyage import fleet_running  # noqa: PLC0415

    try:
        if where == "/fleet/leave":
            said = f"left stopped; {forget(board.root)} stale pid file(s) cleared"
        else:
            if fleet_running(board.root):
                raise ValueError("the fleet is already running")
            if board.fitting and not board.fitting.said()["done"]:
                raise ValueError("this board is already running something; start the fleet once it has finished")
            ready_to_sail(board.root)
            board.fitting = cast_off(board.root, board.fitting.said()["lines"] if board.fitting else None)
            said = "starting the fleet"
        board.send(200, said, TEXT)
    except (ValueError, OSError) as refused:
        board.send(400, str(refused) or type(refused).__name__, TEXT)
    return True
