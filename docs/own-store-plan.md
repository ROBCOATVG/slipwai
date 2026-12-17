# Phase 28: a project may bring its own store

A plan, written 2026-12-17, the day three slices of one Python project on SQLite sat waiting on a person for a
seed door their language package did not ship. The fix that day was two: the package got its door (python
1.2.0), and the keel let a project build its own in `project.mk` (#231). This plan takes the second answer
one step further: a project can choose no shipped store at all, and the fleet builds the one it needs.

**Status, 2026-12-17:** planned, nothing built. Depends on #231 (`project.mk`, and Try it reading a target
from it).

**The principle the plan serves:** the harness never needs to know *which* database a project uses. It needs
a handful of targets to exist, and a store adapter that passes the shipped contract suite. Everything else is
the project's. **A project made before this phase behaves exactly as it does today**: `memory`, `sqlite` and
`postgres` stay as they are, with their proven adapters, containers, CI services and cloud provisioning.

## 1. What is true today

**The choice is made at init and the keel knows every option by name.** The `persistence` axis in
`catalog.json` has three options, and `memory` is always shipped beside whichever is chosen
(`axes.py` refuses a catalogue where it is not). Each option names its containers, whether it migrates, whether
it has an integration suite, and which targets can deploy it. Beyond the catalogue, the keel names stores in
code: `project/compose.py` (`CONTAINER_ADDRESSES`), `project/ci_services.py`, the README prose in
`backing_service_prose.py` and `write_model_prose.py`, `entry_stores.STORED`, `handover.STORES`, the board's
stack form, `stack_proposal`, `images.py` and the matrix's `STORES`.

**What the harness actually calls is short.** Try it runs `make migrate` where the Makefile has it, then
`make seed-<service>` (or, since #231, `make -f project.mk seed-<service>`). CI runs `make ci`, which adds
`audit` and `test-integration`. Deploy runs the target package's migration step. Nothing in the fleet's own
scripts calls `services-up`; it is a person's and the README's.

**What a store has to get right is subtle, and the shipped adapters are proven.** Unique (stream, version),
append-only enforced in the database, units of work that nest without tangling, the tag index. The contract
suite (`tests/contract/event_store_contract.py` and its siblings) is what proves it, and each shipped adapter
runs it in `make verify` or `make test-integration`, nightly in the matrix.

## 2. The option

**A fourth `persistence` answer, `own`: the project brings its store.** At init it generates exactly what
`memory` does: the port, the in-memory adapter, the contract suites. So a project builds and passes its gates
end to end before any database exists. On top of that:

- **A `project.mk` with the store contract written out as comments**, one block per target the harness may
  call, each saying who calls it and what it must do. Nothing in it runs until the project fills it in.
- **README prose saying the store is the project's**, what the contract is, and that the in-memory adapter is
  what runs until a slice wires the real one.
- **`project.json` records `persistence: own`**, so the board, the captain and `/sail` know the store is a
  decision still to make rather than a fact.

**Targets: `none` and `existing` only.** A cloud target provisions what it knows by name (`postgres` → `rds`);
it cannot provision a store it has never heard of, and provisioning is a person's (`need_owner.PERSONS`). On
`existing`, the deployment connects to a store the person runs, through an address they give.

**Every backend offers `own` without its package changing.** The option needs nothing from a language
beyond what `memory` already needs, so the keel adds it to every backend that answers `memory`, and a
language package release is not on this phase's path. *(Open question 1.)*

## 3. The store contract

The targets the harness calls, all optional, each looked up in the Makefile first and `project.mk` second:

| Target | Called by | Must |
|---|---|---|
| `store-up` | Try it before the app starts; CI before `test-store` | start whatever the store needs locally, idempotently, and return when it answers |
| `migrate` | Try it before the app starts; deploy on `existing` | bring the schema up to date, and do nothing on a second run |
| `seed-<service> FILE=<json>` | Try it, before a story's first step | append each given through the service's own adapter at its stream's version, skipping one already there (#231) |
| `test-store` | CI, as part of `make ci` | run the shipped contract suite against the real adapter |

**One lookup for all of them.** #231 taught `try_it.py` to find `seed-<service>` in either file. This phase
lifts that into one helper the harness shares (Try it's `migrate`, CI's `make ci`, deploy's migration step),
so a target is found the same way wherever it is called.

**`project.mk` is still never included by the Makefile.** That is what lets the mender write it: nothing in
it can change what a gate runs. CI calls `make -f project.mk test-store` as a step of its own where the
target exists. *(Open question 3.)*

## 4. How the run fills it in

**The store is a decision, made when a slice first needs data to survive a restart, not at init.** The
planning skill's `evaluate-existing-solutions` preflight compares candidates; the decision skipper writes the
choice with an ADR marked `Proposed`; the run builds on it while a person accepts it afterwards. That is the
path every other new dependency already takes.

**The slice that needs it writes the adapter and its contract test.** The adapter is service code
(`adapters/driven/event_store_<name>.*`), and its test subclasses the shipped contract suite, so the slice owns
both, as it owns any code. Its composition-root block in `open_event_store` is the slice's too.

**The mender lands the targets.** `store-up`, `migrate`, `seed-<service>` and `test-store` in `project.mk`
are shared surfaces, so a slice hands them back as needs by the fleet, each checked by
`text:project.mk:"<target>:"`. `/sail` already says a missing seed door is the fleet's to mend (#231); this
phase says the same of every row in the table above. **None of it parks for a person.**

**What does park for a person:** a credential the store needs, and anything under `infra/`. Both already do.

## 5. What a gate can trust

**The contract suite is the bar, and it is the same suite the shipped stores pass.** A project's own adapter
is held to it by `test-store` in CI. A check, `check-store`, fails when `open_event_store` opens anything other
than the in-memory adapter while no test subclasses the contract suite for it, so a project cannot wire an
untested store and still go green.

**What it cannot prove, it says.** A store whose test needs a server that CI cannot start passes `make verify`
on the in-memory adapter only, and the README and the board say the real store is unproven.

## 6. Slices

| Slice | What | Where |
|---|---|---|
| 28.1 | `own` in the catalogue, offered to every backend that answers `memory`; generated as `memory` plus the commented `project.mk`, the README prose and `project.json`; matrix row | keel |
| 28.2 | One helper that finds a target in the Makefile or `project.mk`; Try it's `migrate` and `store-up` through it | keel |
| 28.3 | `test-store` in CI where `project.mk` has it; `check-store` | keel |
| 28.4 | `/sail`, the planning skill and the decision skipper: the store as a decision when first needed, the adapter by the slice, the targets by the mender, never by a person | keel |
| 28.5 | Deploy on `existing` runs `migrate` from `project.mk` where it is there | keel, then aws/azure |

One keel MINOR; 28.5's target side is a MINOR on each target package that wants it. No language package
changes. Per one-PR-per-repo, 28.1–28.4 land together.

## 7. Open questions

1. **Every backend, or only those that opt in?** Adding `own` to every backend that answers `memory` needs no
   package release, but a language whose skeleton cannot take a second adapter cleanly would offer an answer
   it cannot honour. The alternative is one line in each `language.json`.
2. **Moving between stores later.** A project on `own` that wants `postgres`, or the reverse, is out of scope;
   today no project moves between the shipped stores either.
3. **Should the Makefile include `project.mk` for these four targets only?** Separate invocation keeps every
   gate safe from it; an include would let `make migrate` mean one thing everywhere. Including it before the
   generated targets means a generated recipe always wins, but a variable `project.mk` sets with `=` could
   still reach a gate's `?=`. Separate invocation is the safer default.
4. **A local container for the store.** `store-up` can start one however it likes; whether the project's
   own Compose file is a place the mender may write, beside the generated `docker-compose.yml`, is
   undecided.
5. **The state rung.** The same option on `write-model: state` would hold a repository adapter to the
   repository contract instead. Likely the same shape; not checked.
