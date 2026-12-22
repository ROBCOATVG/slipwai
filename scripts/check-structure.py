#!/usr/bin/env python3
"""Fail when the keel's own source stops having the shape it claims.

The generated projects get `scripts/check-imports.py`, which fails a build when domain code names an outer
layer. This is the same idea turned on the keel: the rules below are the architecture, written where they
can be enforced rather than only described, so a module cannot quietly start depending on the command line
or grow back into a second `generate.py`.

Four rules, each with a failure it exists to prevent:

1. **Direction.** Imports point inward, toward the tiers that know less. A part of the generated repository
   may read the selection; the selection may not read a part. Without this, `selection` gains an import of
   `project.makefile` "just to reuse a string" and the thing every module depends on starts depending on
   everything.
2. **No cycles.** Python enforces this at import time, but only for the paths that actually get imported —
   and it reports it as an ImportError from whichever module happened to be first. Checked here, a cycle is
   a named pair before anyone pays for it.
3. **Size.** A module over the budget is the state this package was split out of: a file nobody reads
   end to end, whose contents are found by grep and edited in the dark. A module may claim more, in a
   comment that gives the reason — `# budget: 420 — <why this one is long>` — and the gate holds it to
   the claim and to the reason, so going over is a sentence somebody wrote rather than a number nobody
   noticed. The number itself is a tad arbitrary; the sentence is what a reader actually wants.
4. **The import surface.** A package may import only the keel modules `import-surface.txt` lists *for its
   kind*, and that file may list only modules the keel has. Without it, a package leans on a module nobody
   promised it, and a rename inside the keel breaks a language built somewhere this repository cannot see.
   The file is a section per kind — `[language]`, `[target]` — because the two are promised different
   things and the ceiling is on how far into the keel any one kind may reach, not a budget shared between
   them.

The keel knows no package in the other direction either: an absolute import of a `slipwai_language_*` or a
`slipwai_target_*` module anywhere in `src/` is a violation, whichever package it names. A target is on that
list for the reason a language is — the keel names no product, and the keel naming a cloud is precisely what
the clouds were made packages to stop. Written as a rule rather than left as a habit, because the whole of
phase 10 is undone by one `import slipwai_target_aws` that nothing refuses.

Every module the keel has must be named in TIERS. That is deliberate friction. A module arrives with the
slice that brings it back, and the slice says out loud which tier it belongs to.
"""

from __future__ import annotations

import ast
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEL = ROOT / "src/slipwai"

# Each tier may import from earlier tiers and from nothing later. `project.*` is one tier rather than a
# stack of sub-tiers on purpose: within it the order is enforced by rule 2, which needs no maintenance, and
# a hand-kept sub-tier list would be a second place to update every time a part is added.
#
# The tiers are the architecture and they are all declared here from the first slice. Their members are
# not: a tier is empty until the phase that brings its modules back fills it, one slice at a time.
TIERS: tuple[tuple[str, tuple[str, ...]], ...] = (
    # Where the keel's own material is, how a refusal is raised, how a version string reads, what the entry
    # for the release in flight is made of, and what a project's name becomes in each ecosystem's namespace.
    # `ed25519` is here and imports nothing: it is arithmetic over one curve, the standard library's own
    # SHA-512 and no opinion about packages — which is what makes it testable against the RFC's vectors
    # alone (slice 6.5b). `certificates` imports nothing of the keel either: the roots a built keel carries.
    ("foundation", ("assets", "errors", "versions", "changelog", "whats_new", "naming", "logs", "shell_environment",
                    "certificates", "splash", "turn_child", "process_alive", "session_log", "brand", "ed25519",
                    # Whether this app is the release that last wrote the project it opens (2.1).
                    "app_version",
                    # What this machine's owner lets a board on it offer, and where a browser reaches it.
                    "machine_policy",
                    # Who is at a board several people share, on the gateway's word (phase 4 of hosting).
                    "people",
                    # What every catch-up page shares — its opening section and where a finished one is
                    # archived — here so the command page in `parts` and the writers in `assembly` both reach it.
                    "catch_up_page",
                    # A conversation's inbox, thread and receipts, carried into every project as the captain's.
                    "talk",
                    # Whether a slice is stuck, read off its activity log: the board's warning and the
                    # captain's wake-up, carried into every project so the two never disagree.
                    "stuck",
                    # Where the product is and how dark a merge is, carried into every project so the
                    # release stage, the slice gate and `slipwai release-state` read one table.
                    "release_state",
                    # What the harbour has spent, from the stages' own records: the board and the bunker.
                    "spend",
                    # A file read once until it changes, which the records' readers in this tier share.
                    "file_memo",
                    # A fairway's careen rows, carried into every project: the harbourmaster's writer and the
                    # board's reading of which feature still owes each row.
                    "careen",
                    # Which features a person closed, and which slices that finishes: read by the board and, for the
                    # decision ceiling, by the captain, so the two counts are one.
                    "features_closed",
                    # A person's go-ahead to a park, planned once: the board's button and `fleet.py go`.
                    "go_ahead")),
    # What a caller may ask for, what an option declares about the feature it owns, what an optional
    # dev-tooling hook is, where a project goes to production, what differs per package and where each
    # backend answers its probes. The registry and the loader land here in phase 2.
    ("contract", ("registry", "family_only", "renamed", "language_shape", "language_directory", "extension_directory",
                  # What a project is given of an extension, and what stays the package repository's (#119).
                  "extension_given",
                  "features", "extensions", "extension_shape", "extension_tools", "hooks", "guards",
                  "telegraph", "targets", "target_shape", "target_protocol", "target_directory",
                  # The fifth kind: where a repository lives and its CI runs, read and imported as a target is.
                  "forge_shape", "forge_protocol", "forge_directory",
                  "axes", "catalog", "rungs",
                  # Who signs in, asked once in place of the two identity axes. Here beside `axes` because
                  # it is a reading of the catalogue and nothing else: no prompt, no page, no flag.
                  "identity",
                  "catalog_checks", "catalog_merge",
                  # A named set of answers — which languages, which axes, which extensions — read as a
                  # document and nothing more, which is why it sits with the other shapes the chandlery
                  # asks about rather than with the answers it resolves to.
                  "quickstart",
                  "catalog_options", "loaded", "loaded_targets", "backends", "probes", "ecosystems", "npm_workspace",
                  # Which forge a remote is on, chosen from the installed ones, and asking it through its script.
                  "loaded_forges",
                  "examples", "harness", "harness_cli",
                  "images")),
    # One validated answer per axis, which applications a project has, and what they add up to being able
    # to do.
    # `captain_decisions` reads back what a stream's captain agent decided, for the board.
    # `chart_rows` is each charted slice's feature, capability and fairway, read off the charts as text.
    # `capability_rows` is the project's own capabilities report, normalised once for the board's fold.
    ("answers", ("captain_decisions", "chart_rows", "capability_rows",
                 "selection", "origin", "layout", "services", "tooling", "capabilities", "berths", "fleet",
                 "fleet_record", "inbox_rows", "timeline", "deck",
                 # What a person does about each block on the board: why, the steps, and an answer held.
                 "block_actions",
                 # Whether trunk holds what a need asks for, read the harbourmaster's way (#154).
                 "need_check", "refusal_said",
                 # Whether the folder is level with the forge's trunk, and which trunk commits only it has:
                 # read by the board and by `migrate`'s catch-up page.
                 "checkout_level",
                 # Who acts on a need and why, the mender's rule and the board's alike, and the board's
                 # reading of it over the harbour's attempts (#172).
                 "need_owner", "need_who",
                 # What the board says to the fleet, placed in an inbox; a conversation read the way a person
                 # reads it, with what they have seen; and what a captain decided, off its orders and events.
                 "talk_said", "talk_fold", "captain_files",
                 # Where an answer a person placed was aimed, and where it honestly stands.
                 "talk_placed",
                 # Who accepts a whole capability — the hand or a person — read once for the board's fold.
                 "demos",
                 "toolkit", "platform", "convergence", "delivery_facts", "programme", "quick_wins",
                 "uncommitted", "wrappers", "strategy_record", "strategy", "survey", "structure", "big_picture",
                 "deployment_shapes",
                 # Whether a project's stacks still parse — a reading of a tree, like the survey beside it.
                 "infra_check",
                 "big_picture_guards", "manifest")),
    # One module per part of the repository being generated.
    ("parts", ("project",)),
    # The whole of a project, assembled and written, and the whole of it again from a newer keel — and the
    # same material assembled for a harness to install with no project at all, which is this tier for the
    # same reason the rest of it is: it reads every part.
    ("assembly", ("plugin", "native", "unlabel", "relocate", "githooks", "strategy_steps", "next_steps", "scaffold",
                  # Where a run's own state lives since 2.1, and the move `migrate` makes into it.
                  "run_folder",
                  "adopt_report",
                  "add_service", "adopt",
                  "migration_legacy", "migration_flight", "migration_settings", "migration_claims",
                  "migration_sentence", "migration_slices", "migration_crossing", "migration_result", "migration_merge",
                  "migration_renames",
                  # `project.json` merged as a record: a key order is not a change either side made.
                  "migration_manifest",
                  # An extension file a project is no longer given, kept where the project changed it (#119).
                  "migration_withheld",
                  # An elected extension's copy in a project against the installed package, for the catch-up page.
                  "extension_copies",
                  # A split whose `parallel_ok_with` was never filled in, for the catch-up page.
                  "migration_beside",
                  # Local trunk commits the forge has not got, named on the catch-up page and never moved.
                  "migration_stranded",
                  # A guard an elected extension has and nobody agreed to, said by `migrate` and never agreed for.
                  "guards_offered",
                  "replay", "catch_up", "migrate", "resurvey", "confirm", "converge", "shape_converge")),
    # The command line, and the entry point the executable is built from.
    ("edge", ("cli", "__main__", "preflight", "upgrade", "cli_confirm", "cli_init",
              # The `./init` a new project is handed over to, in a terminal and in the background, and
              # the login service that keeps the board up for the window that cannot start one, and which
              # file the board it keeps up was started from.
              "init_run", "at_login", "board_build",
              "cli_prompts", "cli_interview", "cli_offered", "cli_language", "cli_search", "cli_add", "cli_adopt",
              # The interview `generate` runs when it is given nothing, and the quickstart it offers first.
              "cli_generate", "cli_quickstart", "quickstart_install", "cli_migrate",
              # The chandlery client: the index, a release file, an install as one
              # transaction, the plan a verb shows first, and upkeep after a keel moves.
              "index_schema", "language_index", "language_release", "language_install", "language_plan",
              "language_upkeep", "browser_app",
              # What a release holds of a package in a git repository: what `HEAD` tracks, asked of git.
              "release_tracked",
              # `upgrade`'s extension step: installed against published.
              "extension_upkeep",
              # The other kind of package: its install, its scaffold, and the two verbs over them.
              "extension_install", "extension_removal", "target_install", "cli_target", "cli_install",
              "forge_install", "cli_forge", "forge_templates",
              # A host no installed forge claims: the forge in the index that answers there, named.
              "forge_offer",
              # A person choosing the forge for a project that exists, recorded and committed (26.1e).
              "forge_use",
              "package_new", "package_templates", "language_templates", "target_templates", "package_release",
              "package_version", "package_sources", "cli_extension", "cli_package",
              "trust", "cli_trust", "channel", "channel_new", "channel_page", "cli_channel",
              "cli_telegraph", "cli_release_state", "harbour", "cli_fleet",
              # The read side served to whatever is doing the work: the tools and the stdio session.
              "mcp", "cli_mcp",
              # The board, as a page a person answers from: the render, the server and the verb — and
              # what bare `slipwai` does, which is open that same board. `seats` is the one piece of state
              # that server has, which is a window each: every route beside it is a fold of files on disk.
              "page_shell", "agent_view", "board_layout", "stage_branch",
              "seats", "console_agents", "console", "console_page", "attention",
              # The conversation that writes a brief before a project exists, on the console's shape.
              # And a page of the board's as one file to send: the prototype's, and a storyboard's.
              "page_copy",
              "brief_faults", "brief_session", "brief_page",
              # The Agent Client Protocol's client half: the session behind the board's conversations, what
              # the board is set to run them on, and the page that sets it.
              "acp", "board_settings", "settings_page", "board_agent", "turn_cards", "stage_session",
              "stage_steps", "agent_ready", "agent_install",
              # What a route needs on the machine, the board installing it where the machine has none, and
              # the app opened from a download: placing itself, registering the board, opening it.
              "prerequisites", "machine_probe", "tool_install", "machine_card", "first_run", "app", "update_strip",
              "terminal_command",
              # Where trunk's CI is read, asked before the fleet sails rather than at its first merge.
              "trunk_remote",
              "bridge", "bridge_page", "fleet_page", "timeline_page",
              "cli_bridge", "cli_start",
              "goes_live", "who_opens", "who_builds", "redraw", "profiles", "interview_page",
              # The interview's rows, split from its questions at the seam that module's budget names:
              # which control a question gets depends on its kind, never on which flag it becomes.
              "interview_form", "handover",
              "adopt_page", "ground_card", "stack_proposal", "strategy_form", "adoption_run",
              "adoption_flow", "adoption_card",
              # The machine's own folder chooser, which a browser may not be and never could be, and the
              # one control every page that asks for a folder shows.
              "folder_choice", "hosted_folders", "folder_field",
              # A project deleted, from the voyage's Project tab or the command line, so it can be started again.
              "project_removal", "cli_project",
              # A project brought up to this slipwai from its Voyage, for a person with no terminal to migrate in.
              "project_update", "update_card",
              # Where the project stands, read for the board's Voyage window: the stages, the slices, the
              # model, and who answers at each stop of the run.
              # A surface page read as the board reads it, in one place: the Voyage window, the upstream
              # stop and `brief check` all approve or count the same states.
              # And what its storyboard says each surface is — built, planned, changed or new — read from the marks.
              # And a feature with no surface at all: the grounds for saying so, and the record of it.
              # And the surfaces a hand-over suggested a feature touches, which a drawing of none has to answer.
              # And which feature is in hand, and whether the model and the split hold that feature yet.
              "framed", "no_surface", "surface_hint", "drawn", "feature_stages", "drawing_budget",
              "passage", "slice_rungs", "voyage", "wheel", "dials", "settings_card", "voyage_page", "landing_page",
              # One captain's own window: its deck and harbour lines as one timeline, and its output.
              "captain_page",
              # And Try it, the app at trunk's newest merge for a person to use, started from that window.
              # And its stories drawn under the capabilities they belong to, which the card places.
              "try_stories", "try_card", "try_as",
              # And what a person said after using it: the record under docs/feedback, and its card there.
              "feedback", "feedback_card", "feedback_reading", "fleet_halt",
              # And a further feature handed over there: the document a person attaches, checked; the
              # conversation with the project's agent that ends in one idea; and the Next features tab.
              "intake_document", "intake_talk", "intake_card",
              # And Feedback's New scope as a second door into that one conversation.
              "intake_feedback",
              # And the requirement ids a handed-over document shares with the specifications: a warning.
              "intake_overlap",
              # And the surfaces the hand-over's agent thought the idea touches: a hint kept with the idea.
              "intake_surfaces",
              # And every decision the fleet took, readable, each with the receipt the ceiling counts: one entry
              # read for a person — its sentence, its options split — and its card, in the tab and the slice's window.
              "decision_entry", "decision_log", "decision_cards",
              # And what each working slice is doing now, read off its activity log and drawn there.
              "activity", "live_page",
              # And one slice's card there — where it stands on the ladder and how it got there — and a
              # capability's film: the hand's one recording of the whole walk, a chapter a slice.
              "film", "slice_card",
              # And the slice's example map, read off its examples file and drawn in its window.
              "example_map", "example_map_source", "example_map_page",
              # And the stop above the chart answered without a person, where the project says so — never past
              # a person's word to a stage (kept with what was said), or a review with something to discuss —
              # and the storyboard's card on the Screens tab, with what the drawing found and the conversation.
              "stage_talk", "step_record", "review_reading", "upstream", "storyboard_card", "storyboard_script",
              "storyboard_kinds",
              # And the board kept current: one read of a project shared by every poll, the one poll that
              # carries every band, the one list of what waits on a person, and the Fleet tab's machinery.
              "board_read", "voyage_live", "on_you", "fleet_tab",
              # And each feature of the project, folded from that read: built, what it owes, finished; which
              # feature a window shows, in its address; and the Screens card, drawn for whichever is in view.
              "feature_fold", "feature_scope", "screens_card",
              # And the rail beside a project of several features, All features' overview, and its swimlanes.
              "feature_rail", "feature_passage", "feature_owed",
              "feature_overview", "feature_swimlanes", "feature_view",
              # And closing a built feature: the record and its receipts, the dialog, and the Carried over list.
              "feature_closed", "feature_close", "carried_over",
              # And trunk on it: what the trunk mender did about a red trunk, folded, and drawn as a band,
              # a card on the Fleet tab and an item under Waiting on you; and whether the folder the board
              # reads is level with the forge's trunk (`checkout_level`, in answers: migrate reads it too).
              "trunk_story", "trunk_card",
              # And every press on the board said: pressed, working, and what came of it.
              "press_feedback",
              # And Continue the build, locked: shown disabled with why, never hidden.
              "launch_lock",
              # And the one next step at the top of the Voyage, in one shape at every pause.
              "your_turn",
              # And Waiting on you as an inbox: a compact row and one button per thing, by section.
              "waiting_inbox", "waiting_lists", "ask_card", "ask_check", "planner_card",
              # And talking to the fleet: a conversation drawn, what it adds to a card and to the one list,
              # a captain's window, the captains on the board, and the routes every message goes through.
              "talk_page", "talk_waits", "talk_card", "captain_window", "captains_strip", "talk_routes", "agent_routes",
              # An answer shown on the row it was sent from, and the one check that a POST is the board's own.
              "talk_marks", "post_guard",
              # A block's action line drawn on its card, and Approve and Reject where it waits on a mock-up.
              "park_verdict", "block_card",
              # The big Go ahead button's route: the go-ahead `go_ahead` plans, written from the board.
              "park_go",
              # What a handed-over document stands on, carried in with it.
              "design_docs",
              # The same folder read before it is handed over, and the verb that prints the reading.
              "brief_check", "cli_brief",
              # And the documents that window links to, rendered rather than served: a person asked to say
              # a specification is good is shown the specification, not its markup.
              "spec_page",
              # The chandlery as a tab of it: `search` and the install verbs, rendered.
              "chandlery_page",
              # The conformance suite a package runs against itself, and its generated-variant
              # matrix: entry points the keel exports rather than modules it reads.
              "conformance", "matrix")),
    # The package's own `__init__`: last, so it may name anything and nothing may name it.
    ("package", ("__init__",)),
)

# A module over this is the file this package was split out of. Tests get the same budget: a suite nobody
# reads is a suite whose duplicate coverage nobody notices.
#
# **What it measures, re-examined at 16.8 now that it is not being spent on paragraphs.** Phase 16 took
# `src/slipwai/project/` from 48% of its lines inside non-docstring string literals to 32%, and the modules
# at the limit from ten to four. The number stays at 350 and it still counts *every* line, which are two
# decisions and not one.
#
# The number stays because it is now binding on code without being moved: the largest modules in the tree
# are 95 to 100% code — `ecosystems.py` at 349 of 349, `test_services.py` at 350 of 350 — and several sit
# exactly here, which is the budget doing the job it was written for rather than catching English.
#
# It counts every line because counting code only would stop it binding at all: measured that way the
# largest module in the repository is exactly 350, so nothing would be over and the rule would be a no-op
# the day it changed. And it would make prose free to keep in Python, which is the incentive phase 16 spent
# eight slices removing. A reader's working set is the file in front of them, whatever its lines hold.
#
# **An asset's own size is deliberately not budgeted.** The largest is `assets/toolkit/commands/sail.md` at
# 355 lines. A page is read top to bottom, has headings to navigate by, and is as long as its subject —
# none of which is true of a module, which is why a module has a budget. What holds an asset instead is
# `tests/test_generated_prose.py`: every token it names must be provided, every value provided must be
# named, and nothing it renders may still carry a marker. That is the drift a page can actually suffer.
MODULE_BUDGET = 350
# A package facade dispatches; anything longer is behaviour hiding somewhere no one looks for it.
FACADE_BUDGET = 40
# **A module that needs more says so where it is read.** `# budget: 420 — <reason>`, one comment line
# anywhere in the module, with the reason on the same line, and the module is held to that number instead.
# The gate checks the sentence and not its merit — it cannot judge a reason, but it can refuse a missing
# one — and three things that would let the annotation go stale: a claim at or under the budget says
# nothing; a module that has shrunk back under the budget carries a permission nobody means any more;
# and a module over what it claimed is over budget again, by the number it chose. A facade cannot claim:
# dispatch is forty lines, and a longer one is behaviour, not a long list.
BUDGET_NOTE = re.compile(r"^#\s*budget:\s*(\d+)\s*(?:[—:-]\s*)?(.*)$", re.MULTILINE)
REASON_WORDS = 5

# The kinds of package whose Python the keel imports, each in a directory of its own, loaded by name at run
# time. Extensions are not here: an extension's executable half is the `init.py` that runs inside a
# generated project, where the keel is not installed and nothing of it can be imported.
PACKAGE_PREFIXES = {"language": "slipwai_language_", "target": "slipwai_target_", "forge": "slipwai_forge_"}
PACKAGES = ROOT / "packages"
SURFACE = ROOT / "import-surface.txt"
# How many keel modules any one kind of package may be promised. The plan's number, read off what the six
# language packages actually import; past it a package is reaching into the keel rather than being answered
# by it, and that is the same question whichever kind is asking.
CEILING = 20
# A section header in the surface: `[language]`, `[target]`. Lines before the first one are the language's,
# which is what the whole file was before there was a second kind to promise anything to.
SECTION = "language"


def tier_of(module: str) -> tuple[int, str]:
    """Which tier a dotted module name belongs to, by its first matching prefix."""
    for index, (name, prefixes) in enumerate(TIERS):
        for prefix in prefixes:
            if module == prefix or module.startswith(f"{prefix}."):
                return index, name
    raise SystemExit(f"check-structure: {module} belongs to no declared tier — add it to TIERS")


def module_name(path: Path) -> str:
    relative = path.relative_to(KEEL).with_suffix("")
    parts = [part for part in relative.parts if part != "__init__"]
    return ".".join(parts) if parts else "__init__"


def imported_modules(path: Path, text: str) -> list[tuple[int, str]]:
    """Every sibling module this one imports, as (line, dotted name). Absolute imports are not ours."""
    here = path.relative_to(KEEL).parent.parts
    found: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node, ast.ImportFrom) or not node.level:
            continue
        # `from .x import y` is level 1 and relative to this module's own package; each extra dot climbs one.
        base = list(here[: len(here) - (node.level - 1)])
        if node.module is None:
            # `from . import x, y` names submodules of the package, not members of a module.
            found += [(node.lineno, ".".join([*base, alias.name])) for alias in node.names]
            continue
        target = ".".join([*base, node.module])
        if target:
            found.append((node.lineno, target))
    return found


def package_imports(text: str) -> list[tuple[int, str, str]]:
    """Every absolute import of a package in a module, as (line, kind, top-level module), anywhere in it.

    Every kind the gate walks, from the one table that names them, so a kind the keel may not know is
    refused the day it is declared rather than the day somebody remembers to add a branch here. `ast.walk`
    rather than the module's body, because a deferred import inside a function is still the keel knowing a
    cloud, and it is the shape somebody reaches for when the top of the file is being watched.
    """
    found: list[tuple[int, str, str]] = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            names = [node.module]
        else:
            continue
        for top in (name.split(".")[0] for name in names):
            found += [(node.lineno, kind, top) for kind, prefix in PACKAGE_PREFIXES.items()
                      if top.startswith(prefix)]
    return found


def import_surface(listing: str, kind: str | None = None) -> set[str]:
    """The modules `import-surface.txt` lists: one dotted name per line, blanks and `#` comments ignored.

    One section per kind of package, headed `[language]` or `[target]`, because the two are promised
    different things and the ceiling is on what any one kind may reach for. `kind` is one section; without
    it, every section at once — which is what holds the file's other direction, since a line naming a module
    the keel has not got is a promise nobody can keep whichever section somebody wrote it in.

    Lines before the first header are the language's. The file was one flat list of what a language may
    import before there was a second kind to promise anything to, and that is what such a list still means.
    """
    found: dict[str, set[str]] = {name: set() for name in PACKAGE_PREFIXES}
    section = SECTION
    for raw in listing.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            found.setdefault(section, set())
            continue
        found[section].add(line)
    if kind is None:
        return {module for modules in found.values() for module in modules}
    return set(found.get(kind, ()))


def keel_modules() -> set[str]:
    """Every module the keel has, by the dotted name a package imports it by (`slipwai.registry`)."""
    return {"slipwai" if name == "__init__" else f"slipwai.{name}" for name in map(module_name, KEEL.rglob("*.py"))}


def keel_imports(text: str, modules: set[str]) -> list[tuple[int, str]]:
    """Every keel module a package module imports, as (line, dotted name), the way Python resolves it:
    `from slipwai import registry` names `slipwai.registry`, a module the keel has, and `from slipwai import x`
    the package `slipwai` where `x` is a name in it rather than a module of its own."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            found += [(node.lineno, alias.name) for alias in node.names if alias.name.split(".")[0] == "slipwai"]
        elif isinstance(node, ast.ImportFrom) and not node.level and (node.module or "").split(".")[0] == "slipwai":
            for alias in node.names:
                named = f"{node.module}.{alias.name}"
                found.append((node.lineno, named if named in modules else str(node.module)))
    return found


def read_module(path: Path) -> tuple[str, str | None]:
    """A module's text, decoded as Python decodes it (UTF-8, or the encoding it declares), and the one line naming it
    when it cannot be decoded or parsed, so the gate reports that rather than a traceback."""
    relative = path.relative_to(ROOT).as_posix()
    try:
        text = importlib.util.decode_source(path.read_bytes())
        ast.parse(text)
    except (SyntaxError, UnicodeDecodeError, ValueError) as error:
        message = error.msg if isinstance(error, SyntaxError) else str(error)
        line = f" (line {error.lineno})" if isinstance(error, SyntaxError) and error.lineno else ""
        return "", f"{relative}: does not parse: {message}{line}"
    return text, None


def size_violation(relative: str, text: str, what: str, budget: int, *, claimable: bool = True) -> str | None:
    """The one line saying this module is longer than it may be, or that its `# budget:` claim is wrong."""
    length = len(text.splitlines())
    note = BUDGET_NOTE.search(text) if claimable else None
    if note is None:
        return f"{relative}: {length} lines in one {what}, over the {budget}-line budget" if length > budget else None
    claimed, reason = int(note.group(1)), note.group(2).strip()
    if len(reason.split()) < REASON_WORDS:
        return f"{relative}: `# budget: {claimed}` gives no reason; say in a sentence why this {what} is long"
    if claimed <= budget:
        return f"{relative}: `# budget: {claimed}` claims no more than the {budget}-line budget; remove it"
    if length <= budget:
        return (f"{relative}: {length} lines is within the {budget}-line budget, so `# budget: {claimed}` is stale; "
                f"remove it")
    if length > claimed:
        return (f"{relative}: {length} lines in one {what}, over the {claimed} it claimed; raise the claim with its "
                f"reason, or split it")
    return None


def surface_violations(modules: set[str]) -> tuple[int, list[str]]:
    """How many packages were read, and each package module's import of a keel module the surface omits.

    The surface is held whether or not a package exists to break it: a line naming a module the keel does
    not have is a promise nobody can keep, and the empty list of phase 1 is checked the same way.
    """
    listing = SURFACE.read_text(encoding="utf-8") if SURFACE.is_file() else ""
    violations = [
        f"{SURFACE.name}: the import surface lists {module}, which the keel does not have"
        for module in sorted(import_surface(listing) - modules)
    ]
    if not PACKAGES.is_dir():
        return 0, violations
    # An empty package directory is a clone that skipped a submodule: nothing in it can be checked. The
    # keel pins no first-party package — one toy fixture is all its own gate reads — but a contributor's
    # checkout may hold their package here, and an empty directory is as wrong there as anywhere.
    violations += [
        f"packages/{entry.name} is not checked out: git submodule update --init packages/{entry.name}"
        for entry in sorted(PACKAGES.iterdir())
        if entry.is_dir() and not entry.name.startswith(".") and not any(entry.iterdir())
    ]
    packages = sorted((kind, directory)
                      for kind, prefix in PACKAGE_PREFIXES.items()
                      for directory in PACKAGES.glob(f"*/{prefix}*/"))
    for kind, directory in packages:
        surface = import_surface(listing, kind)
        name = directory.parent.name
        for path in sorted(directory.rglob("*")):
            relative = path.relative_to(ROOT).as_posix()
            if path.is_symlink():
                violations.append(f"{relative}: a symlink inside {kind} {name}'s source, whose target this gate "
                                  "does not read; a package holds its own files")
                continue
            if "__pycache__" not in path.parts and path.suffix in (".pyc", ".so", ".pyd"):
                violations.append(f"{relative}: a compiled module in {kind} {name}'s source, which this gate "
                                  "cannot read; ship the .py")
            if path.suffix != ".py" or not path.is_file():
                continue
            text, fault = read_module(path)
            if fault:
                violations.append(fault)
                continue
            violations += [
                f"{relative}:{line}: {kind} {name} imports {module}, which is not on the import surface "
                f"listed in {SURFACE.name} for a {kind}"
                for line, module in sorted(set(keel_imports(text, modules))) if module not in surface
            ]
    return len(packages), violations


def main() -> int:
    modules = sorted(path for path in KEEL.rglob("*.py"))
    packages, violations = surface_violations(keel_modules())
    graph: dict[str, set[str]] = {}

    for path in modules:
        relative = path.relative_to(ROOT).as_posix()
        text, fault = read_module(path)
        if fault:
            violations.append(fault)
            continue
        name = module_name(path)
        facade = path.name == "__init__.py"
        too_long = size_violation(relative, text, "package facade" if facade else "module",
                                  FACADE_BUDGET if facade else MODULE_BUDGET, claimable=not facade)
        if too_long:
            violations.append(too_long)
        if ast.get_docstring(ast.parse(text)) is None:
            violations.append(f"{relative}: no module docstring saying what part this is")

        violations += [
            f"{relative}:{line}: the keel imports a {kind} package: {package}"
            for line, kind, package in package_imports(text)
        ]
        index, tier = tier_of(name)
        graph[name] = set()
        for line, target in imported_modules(path, text):
            target_index, target_tier = tier_of(target)
            graph[name].add(target)
            if target_index > index:
                violations.append(
                    f"{relative}:{line}: {tier} imports {target_tier}: {name} -> {target}. "
                    "Imports point inward; move what is shared into a tier both may read."
                )

    # Rule 2: a cycle anywhere, reported as the pair that closes it rather than as an ImportError later.
    for name in sorted(graph):
        seen: set[str] = set()
        stack = [(name, [name])]
        while stack:
            current, route = stack.pop()
            for target in sorted(graph.get(current, ())):
                if target == name:
                    violations.append(f"import cycle: {' -> '.join([*route, target])}")
                    stack.clear()
                    break
                if target not in seen:
                    seen.add(target)
                    stack.append((target, [*route, target]))

    for path in sorted((ROOT / "tests").glob("*.py")):
        text, fault = read_module(path)
        if fault:
            violations.append(fault)
            continue
        too_long = size_violation(path.relative_to(ROOT).as_posix(), text, "suite", MODULE_BUDGET)
        if too_long:
            violations.append(too_long)

    if violations:
        print("check-structure: the source does not have the shape it claims\n", file=sys.stderr)
        for violation in sorted(set(violations)):
            print(f"  {violation}", file=sys.stderr)
        return 1
    listing = SURFACE.read_text(encoding="utf-8") if SURFACE.is_file() else ""
    promised = ", ".join(f"{len(import_surface(listing, kind))} for a {kind}" for kind in sorted(PACKAGE_PREFIXES))
    print(f"check-structure: {len(modules)} modules, {len(TIERS)} tiers, no upward imports and no cycles; "
          f"{packages} package(s) import only what the surface promises — {promised}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
