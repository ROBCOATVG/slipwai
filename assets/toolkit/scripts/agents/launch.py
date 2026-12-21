#!/usr/bin/env python3
"""`/launch`: from a drafted specification to a running fleet, with nobody asked again until a captain parks.

`/draft` stops at `specs/<feature>/spec.md` so a person can read it; this is what they run having read it,
and what the board's **Continue the build** button runs. Three steps, each skipped where it is already done:
the chart and the split, in one headless session with `commands/launch.md` as its rules; `/cruise` enabled;
and the fleet cast off (`fleet.py start`). The session is told which stage it is (`SLIPWAI_STAGE=launch`) the
way a captain tells a `/sail` session, because the page it reads has two faces.

    python3 scripts/agents/launch.py                # chart and split if needed, enable, cast off
    python3 scripts/agents/launch.py --boilers 2    # passed through to the fleet
"""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import clearance  # noqa: E402
import feature_stages  # noqa: E402 — carried beside this script; the board asks the same of it
import harness  # noqa: E402
import landing  # noqa: E402

ROOT = harness.ROOT
COMMAND = ROOT / "commands/launch.md"
SPECS = ROOT / "specs"


def specified() -> bool:
    return SPECS.is_dir() and any(SPECS.glob("*/spec.md"))


def feature() -> str:
    """The feature this launch is about: a new one not yet split, else the one more work is for, else the one
    `.specify/feature.json` names (`feature_stages.work_in_hand`)."""
    return feature_stages.work_in_hand(ROOT)[0]


def extension() -> str:
    """The idea under `docs/intake/` whose slices this launch adds to an existing feature, or `""`."""
    return feature_stages.work_in_hand(ROOT)[1]


def split() -> bool:
    """Whether a chart holds a slice of the feature in hand, which is what the fleet lights captains from.

    Of that feature, not of the project: a finished first feature's chart said a further feature was split,
    and its launch cast off a fleet with nothing to start. Where nothing says which feature is in hand, the
    project's own answer is the only one there is.
    """
    if extension():
        return feature_stages.extension_split(ROOT, extension())
    named = feature()
    if named:
        return feature_stages.split_for(ROOT, named)
    charted, _ = clearance.chart()
    return bool(charted.get("slices"))


def unwritten() -> str:
    """The feature in hand where the chart holds its slices and its split wrote no `story-split.md`, or `""`:
    charted, and not split whatever the chart holds (`feature_stages.split_written`)."""
    named = feature()
    if not named or extension() or not feature_stages.split_for(ROOT, named):
        return ""
    return "" if feature_stages.split_written(ROOT, named) else named


def chart_and_split() -> int:
    """The upstream stages, in one dispatched session. Its exit status, or a refusal's."""
    try:
        chosen, said = harness.choose()
    except harness.NoHarness as refusal:
        print(f"launch: {refusal}", file=sys.stderr)
        return 2
    template, why = harness.template(chosen)
    line = template.replace("{prompt}", shlex.quote(harness.prompt_for(chosen, "launch", COMMAND, feature() or None)))
    line += harness.model_flags(chosen, harness.session_model(chosen))
    print(f"{said}; {why}", flush=True)
    print(f"+ {line}", flush=True)
    # More work for a feature already split: the session charts the slices added for that idea, and no others.
    environment = {**harness.child_environment(chosen), "SLIPWAI_STAGE": "launch",
                   **({"SLIPWAI_EXTENDS": f"docs/intake/{extension()}"} if extension() else {})}
    # While a fleet is running, a commit on local trunk is one the harbourmaster cannot bring forward: the
    # session works on a branch of its own, which is pushed and landed through the full gate (`landing.py`).
    aside, left = landing.step_aside("launch", feature() or "feature")
    # Which idea this launch charts, asked before the session: once its slices are charted the stages are
    # about the next idea waiting, and asking again then said the session had split nothing.
    charting = extension()
    try:
        exited = harness.run_session(shlex.split(line), ROOT, environment)
        if exited:
            print(f"launch: the session exited {exited}; nothing was cast off", file=sys.stderr)
            return exited
        if not (feature_stages.extension_split(ROOT, charting) if charting else split()):
            print(f"launch: the session ended without a split{' of ' + feature() if feature() else ''}, so there "
                  "is nothing to light a captain for; read its "
                  "last lines above — a park there names what a person has to decide", file=sys.stderr)
            return 1
        if unwritten():
            print(f"launch: the session charted {unwritten()} and wrote no specs/{unwritten()}/story-split.md, "
                  "so the split has not run: the chart holding the slices is `make chart` reading the model, and "
                  "the split's document — its candidates, each slice's surfaces and states, the slice graph — is "
                  "what the fleet orders and names them by (`skills/story-splitting/SKILL.md`). Nothing was "
                  "cast off; run the launch again and it carries on from the split", file=sys.stderr)
            return 1
        return 0
    finally:
        if aside:
            print(f"launch: {landing.step_back(aside, left, f'Launch {feature() or aside}')}", flush=True)


def main(argv: list[str]) -> int:
    if set(argv) & {"--help", "-h"}:
        print((__doc__ or "").strip())
        return 0
    if os.environ.get("SLIPWAI_STAGE") == "launch":
        # The session this script started asked the script what it takes, and was given another session
        # that asked the same: one inside the other until they were ended by hand.
        print("launch: this session is the launch itself; it does the stage's work and starts no other",
              file=sys.stderr)
        return 2
    if not specified():
        print("launch: no specs/<feature>/spec.md to build from. `/draft docs/prd.md` writes one from a product "
              "requirements document, and `/speckit-specify` writes one with you", file=sys.stderr)
        return 2
    if split() and not unwritten():
        print(f"{feature() or 'the project'} is charted and split already; enabling /cruise and casting off",
              flush=True)
    elif (code := chart_and_split()):
        return code
    enabled = subprocess.run([sys.executable, str(HERE / "cruise.py"), "--set", "enabled=true"], cwd=ROOT,
                             check=False)
    if enabled.returncode:
        return enabled.returncode
    return subprocess.run([sys.executable, str(HERE / "fleet.py"), "start", *argv], cwd=ROOT, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
