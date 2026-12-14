#!/usr/bin/env python3
"""Feedback a person confirmed about work that has merged, carried to slices on the chart with nobody pressing.

A confirmed defect or change in a merged slice is captured as more work for that slice's feature: an idea
under `docs/intake/<slug>/` with `extends`, and a `feedback` file naming the item it came from. The board's
**Model** and **Continue the build** turn such an idea into slices, and each is a person's press. A person
who confirmed feedback has already said go, so the harbourmaster runs the same two steps itself, once a pass
finds one waiting: `model.py`, where the project models, and then `launch.py`, which charts and splits and
hands the branch on to trunk through the full gate. A stream with a slice to build is then lit like any
other.

One at a time, and only the idea the stages above the chart are about (`feature_stages.work_in_hand`): a
new feature a person has not finished specifying is theirs, and this waits behind it. An idea that fails
`TRIES` times is left for a person, with why, where the board's Feedback card reads it (`STATE`); it is
never dropped, and Model and Continue the build still take it.

    python3 scripts/agents/more_work.py           # start the next one in the background, if one is waiting
    python3 scripts/agents/more_work.py --run     # carry the next one here, to its end
    python3 scripts/agents/more_work.py --again <slug>   # give one that was left its tries afresh
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import feature_stages  # noqa: E402 — carried beside this script; the board asks the same of it
import harness  # noqa: E402
import logs  # noqa: E402 — it owns where the run's state lives

ROOT = harness.ROOT
INTAKE = ROOT / "docs/intake"
#: The file in an idea's folder that says it came from confirmed feedback, and which item.
MARK = "feedback"
#: How many times one idea is carried before it is left for a person.
TRIES = 3
#: Where an idea is once its chart is on a branch handed to the harbourmaster, and how long that is waited for.
LANDING, LANDS_WITHIN = "landing", 90 * 60


def home() -> Path:
    return logs.run_dir(ROOT)


def state_path() -> Path:
    return home() / "more-work.json"


def pid_path() -> Path:
    return home() / "more-work.pid"


def state() -> dict:
    try:
        held = json.loads(state_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return {}
    return held if isinstance(held, dict) else {}


def note(slug: str, **said: object) -> None:
    held = state()
    held[slug] = {**held.get(slug, {}), **said, "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    state_path().parent.mkdir(parents=True, exist_ok=True)
    state_path().write_text(json.dumps(held, indent=1) + "\n", encoding="utf-8")


def waiting() -> list[str]:
    """Every idea from confirmed feedback whose slices the chart does not hold yet, oldest first."""
    if not INTAKE.is_dir():
        return []
    return [folder.name for folder in sorted(INTAKE.iterdir())
            if (folder / MARK).is_file() and (folder / feature_stages.EXTENDS).is_file()
            and not feature_stages.extension_split(ROOT, folder.name)]


def landing_now(said: dict) -> bool:
    """Whether this idea's chart is on a branch the harbourmaster has yet to land: charted, and not long ago.
    One it refused is carried again once `LANDS_WITHIN` has passed, as a try."""
    if said.get("at") != LANDING:
        return False
    try:
        since = time.time() - time.mktime(time.strptime(str(said.get("t", "")), "%Y-%m-%dT%H:%M:%SZ")) + time.timezone
    except ValueError:
        return False
    return since < LANDS_WITHIN


def due() -> tuple[str, str]:
    """(the feature, the idea) to carry now, or ("", "") — nothing waiting, its tries spent, or the stages
    above the chart are about something else first."""
    held = state()
    owed = [slug for slug in waiting()
            if int(held.get(slug, {}).get("tries", 0)) < TRIES and not landing_now(held.get(slug, {}))]
    feature, slug = feature_stages.work_in_hand(ROOT)
    return (feature, slug) if slug and slug in owed else ("", "")


def running() -> bool:
    try:
        pid = int(pid_path().read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return False
    try:
        import fleet  # noqa: PLC0415 — beside this script, and heavy; its `alive` is the one that is right on Windows
        return bool(fleet.alive(pid))
    except Exception:  # noqa: BLE001 — a checkout whose fleet will not load: say nothing is running
        return False


def start() -> str:
    """Start the next idea in the background where one is due and none is being carried. What was done."""
    _, slug = due()
    if not slug or running():
        return ""
    home().mkdir(parents=True, exist_ok=True)
    with (home() / "more-work.log").open("a", encoding="utf-8") as out:
        child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--run"], cwd=ROOT, stdout=out,
                                 stderr=subprocess.STDOUT, start_new_session=True)
    pid_path().write_text(f"{child.pid}\n", encoding="utf-8")
    return f"more work: carrying docs/intake/{slug} to the chart, pid {child.pid}"


def models() -> bool:
    try:
        return json.loads((ROOT / "project.json").read_text(encoding="utf-8")).get("profile") == "event-modelling"
    except (OSError, ValueError, AttributeError):
        return False


def step(script: str) -> tuple[int, str]:
    """Run one stage's script to its end. (its exit status, its last line)."""
    done = subprocess.run([sys.executable, str(HERE / script)], cwd=ROOT, capture_output=True, text=True,
                          check=False, encoding="utf-8", errors="replace")
    print(done.stdout + done.stderr, flush=True)
    said = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()]
    return done.returncode, (said[-1] if said else "")[:400]


def carry() -> int:
    """Carry the idea that is due through the model and the chart. 0 where its slices are charted."""
    import landing  # noqa: PLC0415 — beside this script; asked only by the process that carries

    feature, slug = due()
    if not slug:
        return 0
    tries = int(state().get(slug, {}).get("tries", 0)) + 1
    note(slug, tries=tries, feature=feature, why="", at="model")
    # While a fleet runs, nothing is committed on local trunk: the model is written on a stage's branch,
    # which the launch carries on and hands to the harbourmaster with the chart.
    aside, left = landing.step_aside("launch", slug)
    try:
        if models() and not feature_stages.extension_modelled(ROOT, slug):
            code, said = step("model.py")
            if code or not feature_stages.extension_modelled(ROOT, slug):
                note(slug, why=f"modelling it did not add a slice: {said}")
                return code or 1
        note(slug, at="chart")
        # The launch says whether the chart holds the idea's slices before it steps back to trunk, where
        # they are not until the harbourmaster has landed its branch: its exit status is the answer.
        code, said = step("launch.py")
        if code:
            note(slug, why=f"charting it did not add a slice: {said}")
            return code
        note(slug, at=LANDING, why="")
        return 0
    finally:
        head = landing.git("symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
        if aside and head == aside:
            print(f"more work: {landing.step_back(aside, left, f'More work {slug}')}", flush=True)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--again"] and len(argv) == 2:
        note(argv[1], tries=0, why="")
        print(start() or f"more work: docs/intake/{argv[1]} has its tries afresh")
        return 0
    if argv == ["--run"]:
        try:
            return carry()
        finally:
            if pid_path().is_file() and pid_path().read_text(encoding="utf-8").strip() == str(os.getpid()):
                pid_path().unlink()
    print(start() or "more work: nothing to start")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
