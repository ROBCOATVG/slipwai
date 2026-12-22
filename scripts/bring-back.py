#!/usr/bin/env python3
"""What can be brought back next, and what each remaining module is still waiting on.

Version 2 is version 1 taken apart and reassembled, one module at a time, and the plan was written
forwards from the design while the dependencies run backwards from the code. Six slices in phase 2 turned
out to be unbuildable where they were written — `catalog.py` sits near the top of the import graph, not
the bottom; `loaded.py` reads the catalogue it was slated to arrive with; the conformance suite generates
a project and so needs the whole scaffold. Each was found by attempting it.

This finds them on paper instead. `docs/bring-back.tsv` records every module the experiment has, what it
imports, and which asset trees it reads; this reads that against what the keel has now and says which
modules are ready, which are blocked and by what.

    python3 scripts/bring-back.py              what is ready now, and the waves after it
    python3 scripts/bring-back.py --waiting     every module not back yet, and what each waits on
    python3 scripts/bring-back.py --check       fail when the keel holds a module the ledger does not

`--check` runs in the gate. It does not check the order — a person may bring a module back early and
teach the ledger why — only that nothing in `src/slipwai/` is missing from the ledger, so the next
reading of it is complete.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEL = ROOT / "src/slipwai"
LEDGER = ROOT / "docs/bring-back.tsv"
# Which asset tree each name in the ledger's `assets` column stands for. A module that reads a tree the
# keel has not got is blocked on it, which the import graph does not show and which cost phase 2 two
# corrections on its own.
TREES = {
    "TOOLKIT_ROOT": "toolkit",
    "PROFILE_ROOT": "profiles",
    "FRONTEND_ROOT": None,  # nor any frontend: a browser app lives in the family that ships it
    "ADOPTION_ROOT": "adoption",
    "BACKING_SERVICE_ROOT": "backing-services",
    "PRUNER": "backing-services",
    "LANGUAGE_ROOT": None,  # version 2 has none: a language's assets live in its package
}


def trees_here() -> set[str]:
    """The asset trees `assets/` actually holds, read rather than remembered.

    This was a hand-kept list for one slice and was stale the moment the next one landed — it still said
    the toolkit was missing after the toolkit arrived, so `make next` held back every module that reads
    it. A list of directories is a thing the disk already knows.
    """
    return {
        name for name, directory in TREES.items()
        if directory is not None and (ROOT / "assets" / directory).is_dir()
    }


ASSETS_HERE = trees_here()
# Written for version 2 rather than brought back, so the ledger will never hold them.
OWN = {"slice_card", "film", "example_map", "example_map_source", "example_map_page", "board_read", "voyage_live",
       "on_you", "fleet_tab", "demos",
       # Trunk on the board: the trunk mender's attempts and words, folded and drawn; and whether the folder
       # the board reads is level with the forge's trunk (#166).
       "trunk_story", "trunk_card", "checkout_level",
       # A file read once until it changes: the board reads the same records on every request.
       "file_memo",
       # Every press on the board said: pressed, working, and what came of it.
       "press_feedback",
       # A person's go-ahead to a park, planned once, and the board's route that writes it.
       "go_ahead", "park_go",
       # Continue the build, locked: shown disabled with why, never hidden.
       "launch_lock",
       # The one next step at the top of the Voyage, in one shape at every pause.
       "your_turn",
       # Waiting on you as an inbox: a compact row and one button per thing, by section.
       "waiting_inbox",
       # A conversation with a slice: the experiment wrote what a person said into the deck log.
       "talk",
       # The captain as an agent: a slice's stuck warnings shared with the captain, and what each captain decided.
       "stuck", "captain_decisions",
       # Where the product is and how dark a merge is: the release modes rebuilt so something reads them.
       "release_state", "cli_release_state",
       # What the harbour has spent, read from the stages' own records rather than a log field nobody wrote.
       "spend",
       # Talking to the fleet from the board: the windows, the strip, and every message placed in an inbox.
       "talk_said", "talk_fold", "captain_files", "talk_page", "talk_waits", "talk_card", "captain_window",
       "captains_strip", "talk_routes", "talk_placed", "talk_marks", "post_guard",
       # What a person does about each block on the board, drawn on its card, and a verdict given from it (#154).
       "block_actions", "block_card", "park_verdict", "need_check", "refusal_said",
       # Who acts on a need and why, the mender's rule and the board's, and the board's reading of it (#172).
       "need_owner", "need_who",
       "migration_legacy", "migration_flight", "migration_settings", "migration_claims", "migration_sentence",
       "migration_slices", "migration_crossing", "migration_result", "migration_merge", "migration_renames",
       "migration_manifest", "extension_copies", "extension_upkeep", "guards_offered", "migration_beside",
       "migration_stranded",
       "catalog_checks", "catalog_options",
       "cli_offered", "cli_search",
       "project.briefs", "project.prose", "project.sail_section", "project.write_model_prose",
       "project.ladder", "project.capability_gates", "project.careen", "project.harbour", "project.unit_targets",
       "project.domain", "logs", "berths", "hooks", "project.events_index",
       "project.wiring", "project.berth_commands", "extension_shape", "extension_directory", "extension_tools",
       "extension_install", "package_new", "package_templates", "language_templates", "package_release",
       "package_version", "package_sources", "cli_extension", "cli_package",
       # What a release holds of a package in a git repository: the files `HEAD` tracks. Version 2's.
       "release_tracked",
       # What a project is given of an extension, and its changed copy kept across the migration. Version 2's.
       "extension_given", "migration_withheld",
       # An extension taken back in the project it is removed from. Version 2's.
       "extension_removal",
       "conformance.extension", "index_schema", "trust", "cli_trust", "ed25519", "rungs", "renamed",
       "channel", "channel_new", "channel_page", "cli_channel", "telegraph", "cli_telegraph", "fleet", "cli_fleet",
       "bridge", "bridge_page", "cli_bridge", "cli_start", "whats_new", "deck", "brand",
       # The roots a built keel verifies HTTPS against, beside the machine's own. Version 2's.
       "certificates",
       # The picture the Windows app shows while it unpacks, and the words under it. Version 2's.
       "splash",
       # A turn's child heard to its end, and every way it can end said. Version 2's.
       "turn_child",
       # The Fleet tab and the fold under it: the park record, the groups, the processes. Version 2's.
       "fleet_page", "fleet_record", "inbox_rows", "timeline", "timeline_page",
       # The console on the Voyage window: a read-only session of the project's agent, briefed as the
       # harbourmaster, and the dock that talks to it. Version 2's; version 1 had no board to put it on.
       "console", "console_page", "attention", "conformance.frontends",
       # Pointing a checkout at the hooks it carries. Version 2's: version 1 had no hook that held a push,
       # and `core.hooksPath` is per-checkout, so nothing about it could have been brought back.
       "githooks",
       # A record the project wrote that a newer keel keeps elsewhere, moved by `migrate` after the merge.
       # Version 1 never moved one: its ledgers stayed wherever they were first written.
       "relocate",
       # The run's own state moved into `.slipwai/run/` (phase 25.1). Version 1 kept no run state there.
       "run_folder",
       # Whether the app is the release that last wrote the project it opens (2.1). Version 1 had no app.
       "app_version",
       # The catch-up page's opening section and its archive, shared by the two writers of the page and the
       # command that reads it. Version 1 deleted the page, so it had no archive to bring back.
       "catch_up_page",
       # The board's Voyage window: where a project stands, read off the tree, and the landing beside it.
       "passage", "voyage", "voyage_page", "landing_page",
       # One captain's own window. Version 1 showed a captain only as a row and a terminal.
       "captain_page",
       # And Try it on it: version 1 had no board to put a running app on.
       "try_card", "try_stories",
       # And the app opened already signed in, and what a machine's owner lets a board on it offer:
       # version 1 had no board for anybody to host.
       "try_as", "machine_policy",
       # And a folder asked for on one: uploaded, cloned or picked by name, where version 1 had a terminal.
       "hosted_folders",
       # And who is at one that several people share: version 1 had one person at a terminal.
       "people",
       # And a project deleted, from the voyage's Project tab or the command line, so it can be started again:
       # version 1 had no board to start one from.
       "project_removal", "cli_project", "project_update", "update_card",
       # Where a project runs and how it goes live, asked on the page before it is made.
       "goes_live", "who_opens", "who_builds", "redraw", "profiles",
       # And feedback from using it: version 1 had no built product on a board to say anything about.
       "feedback", "feedback_card",
       # And a further feature handed over on it: version 1's only way in was `/sail` in a terminal.
       "intake_document", "intake_talk", "intake_card", "intake_feedback", "intake_overlap", "intake_surfaces",
       # And the decision log: version 1 kept decisions in a file nobody was shown.
       "decision_entry", "decision_log", "decision_cards",
       # And the live strip: version 1's runner printed to a terminal, and nothing kept what it said.
       "activity", "live_page",
       # A window each. The experiment's board served one directory, so it had no table of who is looking
       # at what to bring back. `wheel` is the other half of a board that is answered from: who answers at
       # each stop of a run, which the experiment left to a file somebody edited.
       "seats", "wheel", "dials", "settings_card", "interview_form", "folder_choice", "folder_field",
       "adoption_card", "ground_card", "adoption_flow",
       # The lines a strategy ADR records beyond its name. The experiment decided a strategy by one word.
       "strategy_record", "stack_proposal", "strategy_form", "strategy_steps", "adoption_run",
       # Carrying in what a PRD cites. The experiment had no PRD to start from.
       "design_docs",
       # Where trunk's CI is read, asked before the fleet sails. The experiment merged with no CI to read.
       "trunk_remote",
       # The brief read before it is handed over, and the page reader the board and that check share.
       "drawn", "brief_check", "brief_faults", "brief_session", "brief_page", "cli_brief",
       # The Agent Client Protocol's client half, and what the board runs it on. The experiment had one
       # harness, by name.
       "acp", "board_settings", "settings_page", "board_agent", "turn_cards", "stage_session", "stage_steps",
       "agent_ready", "agent_install", "handover",
       # The app and the machine it lands on (phase 23).
       "prerequisites", "machine_probe", "tool_install", "machine_card", "first_run", "app", "update_strip",
       "terminal_command", "board_build",
       # Reading a drafted document on the board. The experiment had no board to read one on.
       "spec_page",
       # Whether a pid file's process is running, asked without the signal Windows reads as Ctrl-C.
       "process_alive",
       # What a headless session did, read off its event stream for the board's card. The experiment's board
       # printed a tool's name, so there was no reading of its input to bring back.
       "session_log",
       # How far up the ladder a slice in flight has climbed, for the chip on its voyage card. The
       # experiment's board had one column per state and no ladder to read a rung off.
       "slice_rungs",
       # Phase 13: a named set of answers, the verb over it, and the interview that offers one first —
       # which the experiment had no equivalent of, because it asked every question every time.
       "quickstart", "cli_quickstart", "cli_generate", "quickstart_install", "cli_migrate",
       # Who signs in, asked once in place of the two identity axes. Version 1 asked both of everybody, so
       # what there is to bring back is the fault rather than the module.
       "identity",
       "plugin", "native", "mcp", "cli_mcp",
       # The third kind of package. The experiment had clouds in the keel and so had no target package to
       # bring back: its declaration, the protocol its `TARGET` answers, and what `package new` writes.
       "target_shape", "target_protocol", "target_templates", "target_directory",
       "target_install", "cli_target", "cli_install", "loaded_targets", "deployment_shapes", "shape_converge",
       "conformance.target", "conformance.target_probe", "page_shell", "interview_page", "adopt_page", "harbour",
       # The fifth kind (phase 26): a forge as a package. The experiment knew GitHub by name and nothing else.
       "forge_shape", "forge_protocol", "forge_templates", "forge_directory", "forge_install", "cli_forge",
       "conformance.forge", "conformance.forge_probe", "conformance.forge_contract",
       # 26.1d: the forge chosen from origin and asked through its own script; the offer for a host none claims.
       "loaded_forges", "forge_offer", "forge_use",
       # The board's child gets a terminal's environment; the experiment's board was a terminal.
       "shell_environment",
       # `./init` run where the project was just made, in the terminal and in the background for the board.
       # The experiment generated a tree and left the step that finishes it to a sentence in the guide.
       "init_run", "at_login", "infra_check", "harness_cli",
       # The chandlery as a tab of the board. The experiment had no chandlery and no board, so there is
       # nothing of it to bring back: it is `search` and the install verbs with a page around them.
       "chandlery_page",
       # Phase 15: Phase 1 of the modelling method read off a repository the keel did not make. The
       # experiment bundled Event Modeling with event sourcing and so never built one for brownfield.
       "big_picture", "big_picture_guards", "project.big_picture_page", "project.observe_command",
       # A further feature handed to /sail. The session writes the record; a migration leaves a
       # proposal for catch-up. Version 1 had neither, so neither module is in the ledger.
       "project.intake", "project.intake_cleanup",
       # The board pressing its own next button above the chart, where the project asks it to. The
       # experiment's board had no buttons above the chart to press.
       "upstream",
       # A storyboard a person can talk about without a verdict: the conversation kept, the hold a word puts on
       # the board, the review read for them, and the card. The experiment's storyboard had no session.
       "stage_talk", "review_reading", "storyboard_card", "storyboard_script", "step_record",
       # What a storyboard says each surface is — built, planned, changed or new — and the card's chips for
       # them. The experiment drew each feature alone, so its storyboards had one kind of surface.
       "framed", "storyboard_kinds",
       # A feature with no surface ends the mock-up stage cleanly, on grounds. The experiment had no such stage.
       "no_surface",
       # The surfaces a hand-over suggested a feature touches, read for the stage that draws it. The experiment
       # had no hand-over conversation, so nothing suggested any.
       "surface_hint",
       # Which feature is in hand, and whether the model and the split hold it. The experiment built one
       # feature, so every stage could ask the project.
       "feature_stages",
       # How long a drawing may take, read once for the board and the script. The experiment's stage had no clock.
       "drawing_budget",
       # A prototype or a storyboard as one file to send. The experiment's pages never left the board.
       "page_copy",
       # The board by feature: each slice read under the feature its chart row names, and everything the board
       # says per feature. The experiment built one feature, so nothing needed saying per feature.
       "chart_rows", "careen", "capability_rows", "features_closed",
       "feature_fold", "feature_scope", "screens_card", "feature_rail", "feature_overview",
       "feature_swimlanes", "feature_view", "feature_closed", "feature_close", "carried_over",
       # A fleet that stopped is said on the board, and the session reading feedback is shown at work. The
       # experiment had neither a board that outlived its fleet nor a triage session.
       "fleet_halt", "feedback_reading",
       # Every stop on the board as a question from the agent that owns it, and the panel that agent is talked
       # to in. The experiment's board listed parks and told a person which command answered each.
       "ask_card", "agent_view", "ask_check", "agent_routes", "console_agents", "planner_card",
       "waiting_lists", "board_layout", "feature_passage", "feature_owed", "stage_branch"}
# Present, but in a version 2 shape that is not the experiment's yet: `cli` answers `--version` and will
# grow a verb per slice, `assets` holds the paths and not the asset trees, `__init__` and `__main__` are
# the package's own. The ledger's row for each describes what it becomes, not what is here, so they are
# left out of the check that everything back has what it imports.
PARTIAL = {"cli", "assets", "__init__", "__main__"}


@dataclass(frozen=True)
class Module:
    """One row of the ledger: how big it is, what it imports, and which asset trees it reads."""

    lines: int
    needs: frozenset[str]
    assets: frozenset[str]


def ledger() -> dict[str, Module]:
    """Every module the experiment has, by name, with what it needs."""
    rows: dict[str, Module] = {}
    with LEDGER.open(encoding="utf-8") as handle:
        for row in csv.DictReader((line for line in handle if not line.startswith("#")), delimiter="\t"):
            rows[row["module"]] = Module(int(row["lines"]), frozenset(row["needs"].split()),
                                         frozenset(row["assets"].split()))
    return rows


def here() -> set[str]:
    """Every module the keel has now, by the name the ledger calls it."""
    found = set()
    for path in KEEL.rglob("*.py"):
        parts = [p for p in path.relative_to(KEEL).with_suffix("").parts if p != "__init__"]
        found.add(".".join(parts) if parts else "__init__")
    return found


def satisfied(need: str, done: set[str]) -> bool:
    """A need is met by the module itself, or — where the need is a package — by any module inside it.

    It runs one way only. `project.flags` satisfies a need for `project`, because importing the package
    is importing something in it; `project` does not satisfy a need for `project.stage_models`, because
    the package's `__init__` is six lines and knows nothing. The first version had both directions and
    called `project.agents` ready on the strength of an empty `__init__`, which cost an hour of bringing
    modules back that could not import.
    """
    return need in done or any(d.startswith(f"{need}.") for d in done)


def waves(rows: dict[str, Module], done: set[str]) -> list[tuple[list[str], set[str]]]:
    """The remaining modules in the order they can be built, and the asset trees each wave first needs."""
    left = {m for m in rows if m not in done}
    assets, out = set(ASSETS_HERE), []
    while left:
        ready = sorted(m for m in left
                       if all(satisfied(n, done) for n in rows[m].needs) and rows[m].assets <= assets)
        wanted: set[str] = set()
        if not ready:
            ready = sorted(m for m in left if all(satisfied(n, done) for n in rows[m].needs))
            if not ready:
                out.append((sorted(left), {"a cycle or a module the ledger does not hold"}))
                break
            wanted = {a for m in ready for a in rows[m].assets} - assets
            assets |= wanted
        out.append((ready, wanted))
        done |= set(ready)
        left -= set(ready)
    return out


def main(arguments: list[str]) -> int:
    rows, done = ledger(), here()
    if "--check" in arguments:
        unknown = sorted(done - set(rows) - OWN)
        if unknown:
            print("bring-back: the keel holds modules the ledger does not know:\n", file=sys.stderr)
            for name in unknown:
                print(f"  {name}", file=sys.stderr)
            print(f"\n  Run: python3 {Path(__file__).relative_to(ROOT)} --read", file=sys.stderr)
            return 1
        print(f"bring-back: {len(done - set(rows) - OWN)} unknown; {len(done & set(rows))} of {len(rows)} back")
        return 0

    plan = waves(rows, set(done))
    if "--waiting" in arguments:
        for name in sorted(set(rows) - done):
            missing = sorted(n for n in rows[name].needs if not satisfied(n, done))
            trees = sorted(rows[name].assets - ASSETS_HERE)
            print(f"{name:<34} {', '.join(missing) or '—':<46} {', '.join(trees)}")
        return 0

    back = len(done & set(rows))
    print(f"{back} of {len(rows)} modules back. {len(plan)} waves left.\n")
    for number, (ready, wanted) in enumerate(plan, start=1):
        if wanted:
            print(f"  ── first needs the asset trees: {', '.join(sorted(wanted))}")
        total = sum(rows[m].lines for m in ready if m in rows)
        print(f"  wave {number}: {len(ready)} modules, {total} lines")
        if number <= 2:
            print(f"      {', '.join(ready)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
