"""The command line: one question per answer, asked or passed, and the refusals in between."""
# budget: 363 — one row of the dispatch table per verb, and every verb the command has is a row here
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from .assets import DEFAULT_OUTPUT, VERSION
from .browser_app import no_browser
from .catalog import (
    CATALOG,
    PACKAGES,
    axis_choices,
    families,
)
from .catalog_checks import validate_catalog
from .certificates import install as carry_certificates
from .cli_add import (
    add_frontend_main,
    add_service_main,
    converge_main,
    describe_service_main,
    replay_main,
)
from .cli_adopt import adopt_main
from .cli_bridge import bridge_main
from .cli_brief import brief_main
from .cli_channel import channel_main
from .cli_extension import extension_main, hooks_main
from .cli_fleet import fleet_main
from .cli_forge import forge_main
from .cli_generate import interview, prd_files
from .cli_install import install_main
from .cli_language import (
    braced,
    language_main,
    list_main,
    nothing_loaded,
    undeclared_target,
)
from .cli_mcp import mcp_main
from .cli_migrate import migrate_main
from .cli_offered import resolve_requested_backend
from .cli_package import package_main
from .cli_project import project_main
from .cli_prompts import (
    validate_project_name,
)
from .cli_quickstart import applied as quickstart_applied
from .cli_quickstart import quickstart_flag, quickstart_main
from .cli_release_state import release_state_main
from .cli_search import search_main, show_main
from .cli_start import board_or_usage
from .cli_target import target_main
from .cli_telegraph import telegraph_main
from .cli_trust import trust_main
from .errors import GenerationError, failure, refuse
from .extension_upkeep import with_extensions
from .init_run import here as run_init
from .init_run import init_flag
from .language_directory import Package, refusal
from .language_upkeep import after_core
from .loaded import refusals
from .preflight import check as check_requirements
from .registry import RegistryError
from .scaffold import write_project
from .selection import resolve_selection
from .services import FIRST_SERVICE, FIRST_WEB, default_apps
from .targets import check_project_name, managed, offered_backends
from .upgrade import main as upgrade_main

# One verb so far. Each of the others is registered here by the slice that brings its module
# back, so an unknown argument is argparse's refusal rather than a stub that half-answers.
VERBS = ("generate", "add-service", "add-frontend", "describe-service", "migrate", "replay",
         "adopt", "converge", "upgrade", "list", "search", "show", "install", "language", "extension",
         "hooks", "package", "quickstart", "target", "forge", "trust", "channel", "telegraph", "fleet",
         "bridge", "mcp", "brief", "release-state", "project")


def main() -> None:
    """`slipwai <verb>`: `generate` from anywhere, naming a project that does not exist yet; `add-service`,
    `add-frontend`, `describe-service`, `migrate` and `replay` from inside one that does; `upgrade` from
    anywhere, about the command itself rather than about any project. Each verb owns its parser, so
    `slipwai generate --help` is the generator's flags and nothing else's."""
    # Before any verb can fetch: a built keel verifies HTTPS against the roots it carries as well as the
    # machine's, which on a new Windows are too few to verify anything (`certificates`).
    carry_certificates()
    try:
        validate_catalog(CATALOG)
    except RegistryError as error:
        # A language that does not fit the protocol is a fault in the installation, not in the request: one
        # line and a non-zero exit, before any verb has written a file.
        sys.exit(f"slipwai: {error}")
    # A language package that could not load is one line here, once, and the verb runs without it.
    for refused in refusals():
        print(f"slipwai: {refused}", file=sys.stderr)
    try:
        dispatch(sys.argv[1:])
    except KeyboardInterrupt:
        raise
    except BaseException as error:
        # A package's answer that exits ends itself, not the verb, and one that raises is one line naming it
        # rather than a traceback naming no package.
        owner = package_that_raised(error)
        if owner is None:
            raise
        sys.exit(f"slipwai: {refusal(owner.name, owner.root, package_fault(error))}")


def package_that_raised(error: BaseException) -> Package | None:
    """The language package whose code `error` was raised from: the innermost frame of its traceback
    that is a file inside a package's directory. None where no frame is, so the keel's own exceptions
    are never reported under a package's name."""
    roots = [(package, package.root.resolve()) for package in PACKAGES]
    owner = None
    frame = error.__traceback__
    while frame is not None:
        file = frame.tb_frame.f_code.co_filename
        if Path(file).is_absolute():
            owner = next((package for package, root in roots if Path(file).resolve().is_relative_to(root)), owner)
        frame = frame.tb_next
    return owner


def package_fault(error: BaseException) -> str:
    """What a package's code did, as its refusal says it: an exit, or the exception it raised."""
    if not isinstance(error, SystemExit):
        return failure(error)
    return f"tried to exit ({failure(error)}); a package ends itself, not the verb"


def dispatch(argv: list[str]) -> None:
    """Run the verb `argv` names, or say that none was given."""
    if argv[:1] == ["generate"]:
        generate_main(argv[1:])
        return
    if argv[:1] == ["list"]:
        list_main(argv[1:])
        return
    # `hooks` is a verb of its own rather than `extension hooks`: the question it answers — "why did that
    # not run?" — is asked about the loop, by someone who may not know an extension is what to look for.
    for verb, run in (("add-service", add_service_main), ("add-frontend", add_frontend_main),
                      ("describe-service", describe_service_main), ("migrate", migrate_main),
                      ("replay", replay_main), ("adopt", adopt_main), ("converge", converge_main),
                      ("extension", extension_main), ("hooks", hooks_main), ("package", package_main),
                      ("quickstart", quickstart_main), ("target", target_main), ("forge", forge_main),
                      ("trust", trust_main), ("channel", channel_main), ("telegraph", telegraph_main),
                      ("fleet", fleet_main), ("bridge", bridge_main), ("mcp", mcp_main), ("brief", brief_main),
                      ("release-state", release_state_main), ("project", project_main)):
        if argv[:1] == [verb]:
            run(argv[1:])
            return
    # `upgrade` replaces this command with the newest the index has, and `after_core` moves any
    # installed package the new keel would refuse — an upgrade that left them behind would leave a
    # working copy that generates nothing.
    if argv[:1] == ["upgrade"]:
        upgrade_main(argv[1:], languages=with_extensions(after_core))
        return
    # "Where am I?" asked the ways people ask it — `slipwai status`, `slipwai --next` — is `adopt --next`.
    if argv[:1] in (["status"], ["next"], ["--status"], ["--next"]):
        adopt_main(["--next", *argv[1:]])
        return
    for verb, run in (("search", search_main), ("show", show_main), ("language", language_main)):
        if argv[:1] == [verb]:
            run(argv[1:])
            return
    # `slipwai install <name>` installs each name by its own kind's verb (`cli_install`). The short form is
    # what a reader types after a search result; the long ones stay, for `upgrade` and `remove`.
    if argv[:1] == ["install"]:
        install_main(argv[1:])
        return
    # No verb: the board, or — nobody there to see it — the usage message this always printed (`cli_start`).
    argv = board_or_usage(argv)
    parser = argparse.ArgumentParser(
        prog="slipwai",
        description="Scaffold a new product monorepo from a delivery foundation, and grow one afterwards",
        epilog="`%(prog)s generate` asks one question at a time; `%(prog)s generate <name> [flags]` is the "
        "form for scripts and CI. `%(prog)s generate --help` lists its flags. The other verbs — adopting "
        "an existing repository, adding a service, installing a language, upgrading this command — arrive "
        "with the slices that bring them back.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("verb", nargs="?", choices=VERBS, help="what to do; each takes a `--help` of its own")
    parser.parse_args(argv)
    # Every verb returned above, so reaching here means none was given.
    # Built from VERBS, not written out: the list was version 1's for an afternoon and named six verbs
    # this copy has not got, which is a worse answer than no list at all.
    parser.error("a verb is required: " + ", ".join(VERBS))


def generate_main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(
        prog="slipwai generate",
        description="Scaffold a new product monorepo from a delivery foundation",
        epilog="Bare, the questions are asked one at a time; with a name and flags, nothing is asked.",
    )
    parser.add_argument("name", nargs="?", help="new project and repository name")
    parser.add_argument("--profile", choices=CATALOG["profiles"], default=CATALOG["default"]["profile"])
    parser.add_argument("--shape", choices=("skiff", "liner"), default=None,
                        help="deployment size: one environment for staff tools, or the full product stack")
    # Where the project goes to production. Asked second in the interactive form because it decides the
    # menus that follow; a flag whatever the catalog offers, so a script can say `--target none` today and
    # keep saying it the day there is a second answer.
    parser.add_argument(
        "--target",
        choices=CATALOG["targets"],
        default=CATALOG["default"]["target"],
        help="where this project goes to production (default: %(default)s)",
    )
    # Two questions rather than one, because that is how the choice is actually made: which language,
    # then — where the ecosystem has something that owns startup — which framework. They resolve to the
    # single backend key everything downstream is keyed by. `--backend` names that key directly, which is
    # what scripts and CI want.
    frameworks = sorted(
        {backend["framework"] for backend in CATALOG["backends"].values() if backend.get("framework")}
    )
    # Checked by `resolve_requested_backend` rather than by `choices`, so a language or backend that is not installed
    # is refused with the line that installs it, not argparse's "invalid choice"; the help reads as before.
    parser.add_argument("--language", default=None, metavar=braced(families()))
    parser.add_argument(
        "--framework",
        default=None,
        metavar="|".join(frameworks) or "FRAMEWORK",
        help="the framework that owns startup, for a language that offers more than one",
    )
    parser.add_argument("--backend", default=None, metavar=braced(CATALOG["backends"]))
    parser.add_argument("--frontend", default=CATALOG["default"]["frontend"], metavar=braced(CATALOG["frontends"]))
    # What the first service and the first browser app are called: `apps/<name>`, the Compose service, the
    # package. Asked, because a project with several services has no service called "service" — and once
    # `add-service` names every later one, the first one being unnameable would be the odd one out.
    parser.add_argument(
        "--service-name", default=FIRST_SERVICE, metavar="NAME",
        help="the first service's name: apps/<name> (default: %(default)s)",
    )
    parser.add_argument(
        "--frontend-name", default=None, metavar="NAME",
        help=f"the browser app's name: apps/<name> (default: {FIRST_WEB}; needs a frontend)",
    )
    # What the first service is for, and which bounded contexts it holds. Recorded in `project.json` and
    # read by the delivery loop when slices have to be placed — between services once a later one arrives,
    # and between contexts inside one service as soon as it holds two; nothing scaffolded changes with
    # either answer.
    parser.add_argument(
        "--purpose", default=None, metavar="TEXT",
        help="what the first service owns, in a sentence or two (recorded in project.json)",
    )
    parser.add_argument(
        "--context", action="append", default=None, metavar="NAME",
        help="a bounded context the first service holds; repeat for each (default: the service itself)",
    )
    # One flag per axis, named for the role it fills rather than for a product, and mirroring the flags the
    # generated project's own `./init` takes. Deliberately not `choices`: which options are legal depends
    # on the profile and backend chosen alongside them, so `resolve_selection` validates and says why —
    # argparse would only be able to say "invalid choice".
    for axis, spec in CATALOG["axes"].items():
        parser.add_argument(
            f"--{axis}",
            default=None,
            metavar="|".join(axis_choices(axis)),
            help=f"{spec['prompt'].lower()} to scaffold (default: {spec['absent']})",
        )
    # A named set of answers given at once. Every one of them is a flag above, and a flag typed here wins.
    quickstart_flag(parser)
    init_flag(parser)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--prd", type=Path, default=None, metavar="FILE",
        help="a product requirements document, copied into the project as docs/prd.md: what `/draft` reads to "
             "write the constitution and the first specification, which the board runs after ./init",
    )
    parser.add_argument(
        "--brief", type=Path, default=None, metavar="DIR",
        help="one folder with everything in it: the product requirements document is found inside it and "
             "everything else is carried as design material. `--prd` and `--design` name either half "
             "exactly, and win where both are given",
    )
    parser.add_argument(
        "--design", type=Path, default=None, metavar="DIR",
        help="a folder of design material — a brand sheet, wireframes, a stylesheet — copied into the "
             "project under docs/design/, which the mock-up stage reads before it draws a surface. What "
             "the PRD itself links to is carried there too, without this",
    )
    # A production target needs tools scaffolding does not, and they are checked the moment the target is
    # known rather than at the end of `./init`. Skipped only when another machine will run that.
    parser.add_argument(
        "--skip-checks", action="store_true",
        help="do not check that this machine has what the target's ./init needs (its own tools and a forge)",
    )
    parser.add_argument("--remote", default="", help="the repository the project will be pushed to: the forge it "
                        "is on is asked what this machine needs (a token, a tool), never assumed to be GitHub")
    args = parser.parse_args(argv)
    try:
        named = {axis: getattr(args, axis.replace("-", "_")) for axis in CATALOG["axes"]}
        # Whatever the caller did not answer, the quickstart does — before anything is resolved or checked.
        quickstart_applied(args, named, argv)
        # Bare, or bare but for the flags that have nothing to prompt about, is the interactive form. Saying
        # whether `./init` runs is one of those: it is a decision about what happens after the last question,
        # and a run that declines it is still the interview.
        interactive = all(argument in ("--skip-checks", "--init", "--no-init") for argument in argv)
        if interactive:
            interview(args, named)
        elif args.name is None:
            raise GenerationError("project name is required")
        validate_project_name(args.name)
        check_project_name(CATALOG, args.target, args.name)
        if args.shape is not None and not managed(CATALOG, args.target):
            raise GenerationError("--shape requires a managed deployment target; choose --target or omit --shape")
        if not interactive:
            if args.backend is None and args.language is None and not CATALOG["backends"]:
                raise GenerationError(nothing_loaded())
            if (undeclared := undeclared_target(args.target)) is not None:
                raise GenerationError(undeclared)
            check_requirements(args.target, args.skip_checks, args.remote)
        backend = resolve_requested_backend(args)
        if (unbuildable := no_browser(args.frontend)) is not None:
            raise GenerationError(unbuildable)
        if backend not in offered_backends(CATALOG, args.target):
            offered = offered_backends(CATALOG, args.target)
            raise GenerationError(
                f"--backend {backend} is not offered under the {args.target} target, which can be built on "
                f"{'/'.join(offered)}: a project that cannot be built for where it is going is deliberately "
                f"not emitted. Generate with --backend {offered[0]}, or with --target "
                f"{CATALOG['backends'][backend]['targets'][0]}."
            )
        selection = resolve_selection(named, args.profile, backend, args.target)
        if args.frontend_name is not None and args.frontend == "none":
            raise GenerationError("--frontend-name names a browser app, and --frontend none has none to name")
        apps = default_apps(
            backend, args.frontend, selection, args.service_name, args.frontend_name or FIRST_WEB,
            purpose=args.purpose, contexts=args.context,
        )
        output = args.output.resolve()
        # A parent that cannot be written in is a refusal and not a traceback: `/` on macOS is read-only,
        # and it is what a board started by a login service proposes when nothing else told it where.
        try:
            output.mkdir(parents=True, exist_ok=True)
            staging = tempfile.TemporaryDirectory(prefix=f".{args.name}-", dir=output)
        except OSError as error:
            raise GenerationError(
                f"cannot write in --output {output} ({error.strerror}); choose a directory you can write to"
            ) from error
        destination = output / args.name
        if destination.exists():
            staging.cleanup()
            raise GenerationError(f"refusing to overwrite existing target: {destination}")
        with staging as staged:
            staging_path = Path(staged)
            files, carry = prd_files(args, apps)
            write_project(staging_path, args.name, args.profile, args.target, apps,
                          files=files, shape=args.shape, carry=carry)
            staging_path.rename(destination)
        print(f"created: {destination}")
        # Last, and after the tree is written and committed: `./init` is the step that reaches the network,
        # and a project is no worse off for it having failed than for it never having been offered. Asked for
        # by default only where somebody is sitting at the terminal — a scripted run is given the flag or
        # left with the next step, exactly as `adopt` has it.
        asked_for = args.run_init if args.run_init is not None else interactive
        if asked_for:
            run_init(destination)
    except GenerationError as error:
        refuse(parser.prog, error)
