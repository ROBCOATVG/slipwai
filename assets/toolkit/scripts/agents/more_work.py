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

**To trunk, not to a branch.** The chart is handed to the harbourmaster on a branch, and trunk's full gate
may refuse it. That is read back from the harbour log: a refused chart is mended on its branch by a session
told what the gate said, and handed on again, as one of its tries. The next idea is not started until the
one before it is on trunk.

    python3 scripts/agents/more_work.py           # start the next one in the background, if one is waiting
    python3 scripts/agents/more_work.py --run     # carry the next one here, to its end
    python3 scripts/agents/more_work.py --again <slug>   # give one that was left its tries afresh
"""
from __future__ import annotations

import json
import os
import shlex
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
#: Where an idea is: its chart on a branch handed to the harbourmaster, that branch refused by trunk's gate,
#: or its slices on trunk's chart.
LANDING, REFUSED, CHARTED = "landing", "refused", "charted"
#: What the session that mends a refused chart is asked.
REPAIR = (
    "This worktree is on {branch}, which charts more work for specs/{feature} from docs/intake/{slug}/: the slices "
    "it added to the model, the chart and specs/{feature}/story-split.md, and what it amended in the "
    "specification. The harbourmaster ran the full gate on it rebased onto trunk and refused to land it: "
    "{why} Read commands/launch.md and commands/chart.md for the rules of a chart and a split, and run the "
    "check the refusal names to see it fail. Change what this branch added until that check and `make "
    "check-chart` pass. Never edit a gate or a script, never change a slice that was on trunk before this "
    "branch, and change nothing this branch did not add or amend. Where the only way through is something a "
    "person has to draw, approve or decide, say exactly what in your last line and commit nothing. Otherwise "
    "commit on this branch and stop: do not push, land, chart anything else or cast off."
)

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
    """Every idea from confirmed feedback whose slices trunk's chart does not hold yet, oldest first: those
    still in `docs/intake/` here, and those whose folder went with their chart onto a branch."""
    here = [folder.name for folder in sorted(INTAKE.iterdir())
            if (folder / MARK).is_file() and (folder / feature_stages.EXTENDS).is_file()
            and not feature_stages.extension_split(ROOT, folder.name)] if INTAKE.is_dir() else []
    away = [slug for slug, said in state().items() if said.get("at") in (LANDING, REFUSED) and slug not in here]
    return [*away, *here]


def harbour_said(branch: str, since: str) -> tuple[str, str]:
    """What the harbourmaster last did with a branch handed to it since then: (`landed` or `refused`, why)."""
    try:
        lines = logs.harbour_fold(ROOT)
    except Exception:  # noqa: BLE001 — a harbour log that cannot be read says nothing yet
        return "", ""
    for line in reversed(lines):
        if line.kind in ("landed", "land-refused") and str(line.fields.get("branch", "")) == branch and line.t >= since:
            return ("landed", "") if line.kind == "landed" else (REFUSED, str(line.fields.get("why", "")))
    return "", ""


def settle() -> None:
    """Bring each idea whose chart was handed on up to what became of it: landed, or refused and why."""
    for slug, said in state().items():
        if said.get("at") != LANDING:
            continue
        if not said.get("branch"):  # no fleet was moving trunk, so the chart was committed where it stood
            if feature_stages.extension_split(ROOT, slug):
                note(slug, at=CHARTED, why="")
            continue
        what, why = harbour_said(str(said["branch"]), str(said.get("handed", "")))
        if what == "landed":
            note(slug, at=CHARTED, why="")
        elif what == REFUSED:
            note(slug, at=REFUSED, why=f"trunk's gate refused its chart: {why[:900]}")


def due() -> tuple[str, str, str]:
    """(the feature, the idea, `carry` or `repair`) to do now, or three empty strings — nothing waiting, its
    tries spent, the stages above the chart about something else first, or a chart still on its way to trunk.

    **One idea at a time, all the way to trunk.** The next is modelled on a trunk that holds the one before
    it: two modelled side by side took the same slice ids, each unaware of the other's."""
    settle()
    held = state()
    if any(said.get("at") == LANDING for said in held.values()):
        return "", "", ""
    for slug, said in held.items():
        if said.get("at") == REFUSED and said.get("branch") and int(said.get("tries", 0)) < TRIES:
            return str(said.get("feature", "")), slug, "repair"
    owed = [slug for slug in waiting()
            if int(held.get(slug, {}).get("tries", 0)) < TRIES and held.get(slug, {}).get("at") != REFUSED]
    feature, slug = feature_stages.work_in_hand(ROOT)
    return (feature, slug, "carry") if slug and slug in owed else ("", "", "")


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
    _, slug, what = due()
    if not slug or running():
        return ""
    home().mkdir(parents=True, exist_ok=True)
    with (home() / "more-work.log").open("a", encoding="utf-8") as out:
        child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--run"], cwd=ROOT, stdout=out,
                                 stderr=subprocess.STDOUT, start_new_session=True)
    pid_path().write_text(f"{child.pid}\n", encoding="utf-8")
    doing = "mending the chart trunk's gate refused for" if what == "repair" else "carrying to the chart"
    return f"more work: {doing} docs/intake/{slug}, pid {child.pid}"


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


#: What a person and the board keep here uncommitted: every feedback record, and every idea still waiting.
KEPT = ("docs/feedback", "docs/intake")


def kept(but: str) -> dict[Path, bytes]:
    """The bytes of every file under `KEPT`, but for the idea being carried, before a stage's session runs.

    A session that commits with everything it finds takes these onto its branch, and they leave this checkout
    with it when the stage steps back to trunk: two of a person's three feedback records went that way, and
    the board listed one."""
    found: dict[Path, bytes] = {}
    for place in KEPT:
        for path in sorted((ROOT / place).rglob("*")) if (ROOT / place).is_dir() else []:
            if path.is_file() and (ROOT / "docs/intake" / but) not in path.parents:
                try:
                    found[path] = path.read_bytes()
                except OSError:
                    continue
    return found


def put_back(held: dict[Path, bytes]) -> list[str]:
    """Write back each kept file this checkout no longer has. Never over one that is there."""
    back = []
    for path, body in held.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            back.append(path.relative_to(ROOT).as_posix())
    return back


def session(asked: str, where: Path | None = None) -> int:
    """One headless session, here or in a worktree, told it is the launch. Its exit status, or 2 where none
    can run."""
    try:
        chosen, _ = harness.choose()
    except harness.NoHarness as refusal:
        print(f"more work: {refusal}", file=sys.stderr)
        return 2
    template, _ = harness.template(chosen)
    line = template.replace("{prompt}", shlex.quote(asked))
    line += harness.model_flags(chosen, harness.session_model(chosen))
    environment = {**harness.child_environment(chosen), "SLIPWAI_STAGE": "launch"}
    return harness.run_session(shlex.split(line), where or ROOT, environment)


def repair(feature: str, slug: str) -> int:
    """Mend the chart trunk's gate refused, in a worktree of its branch, and hand that branch on again.

    A worktree, because this checkout holds a person's uncommitted records, some of which the branch tracks:
    git will not switch over them, and nothing here should move while the board is drawn from it."""
    import landing  # noqa: PLC0415 — beside this script; asked only by the process that carries

    said = state().get(slug, {})
    branch, why = str(said.get("branch", "")), str(said.get("why", ""))
    note(slug, tries=int(said.get("tries", 0)) + 1)
    before = landing.git("rev-parse", branch).stdout.strip()
    berth = home() / f"more-work-{slug}"
    landing.git("worktree", "remove", "--force", str(berth))
    made = landing.git("worktree", "add", "--force", str(berth), branch)
    if made.returncode:
        note(slug, why=f"{why} — and its branch {branch} could not be checked out to mend it: "
                       f"{(made.stderr or made.stdout).strip()[:300]}")
        return 1
    try:
        code = session(REPAIR.format(branch=branch, feature=feature, slug=slug, why=why), berth)
        if code or landing.git("rev-parse", branch).stdout.strip() == before:
            note(slug, why=f"{why} — and a session sent to mend it committed nothing")
            return code or 1
        note(slug, at=LANDING, why="", handed=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        print(f"more work: {landing.hand_on(branch, f'More work {slug}')}", flush=True)
        return 0
    finally:
        landing.git("worktree", "remove", "--force", str(berth))


def carry() -> int:
    """Carry the idea that is due through the model and the chart, or mend the one trunk refused. 0 where its
    chart is handed on, or on trunk."""
    import landing  # noqa: PLC0415 — beside this script; asked only by the process that carries

    feature, slug, what = due()
    if not slug:
        return 0
    if what == "repair":
        return repair(feature, slug)
    tries = int(state().get(slug, {}).get("tries", 0)) + 1
    note(slug, tries=tries, feature=feature, why="", at="model")
    # While a fleet runs, nothing is committed on local trunk: the model is written on a stage's branch,
    # which the launch carries on and hands to the harbourmaster with the chart.
    held = kept(slug)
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
        note(slug, at=LANDING, why="", branch=aside, handed=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        return 0
    finally:
        head = landing.git("symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
        if aside and head == aside:
            print(f"more work: {landing.step_back(aside, left, f'More work {slug}')}", flush=True)
        if back := put_back(held):
            print(f"more work: put back {', '.join(back)}, which the stage's commit took with it", flush=True)


def again(slug: str) -> str:
    """A person's *Plan it again*: the idea's tries afresh. What was done.

    Where its chart is on a branch trunk's gate refused, that branch goes back to the gate as it is. It was
    left refused with its reason wiped, so the next pass sent a session to mend a chart with nothing said to
    be wrong with it: three such sessions each committed nothing, and the idea was spent again within
    minutes of being asked for. The gate is what says whether the chart is at fault, and a refusal that was
    trunk's own failure, or one a person has since dealt with, is answered by asking it again."""
    import landing  # noqa: PLC0415 — beside this script; asked only where a branch is handed on

    said = state().get(slug, {})
    branch = str(said.get("branch", ""))
    if said.get("at") == REFUSED and branch and landing.git("rev-parse", "--verify", "--quiet", branch).returncode == 0:
        note(slug, tries=0, why="", at=LANDING, handed=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        return f"more work: {landing.hand_on(branch, f'More work {slug}')}"
    note(slug, tries=0, why="")
    return start() or f"more work: docs/intake/{slug} has its tries afresh"


def main(argv: list[str]) -> int:
    if argv[:1] == ["--again"] and len(argv) == 2:
        print(again(argv[1]))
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
