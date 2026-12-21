# The keel's own local and CI entry points. There are two gates, not one, and this file is where the
# difference is spelled: `make unit` with `make lint` and `make typecheck` is what an increment inside a
# slice runs, and `make verify` is what runs once on the rebased branch before `main` and again in CI.
# Never the full gate in the inner loop — that rule cost the first attempt more than any other.
.DEFAULT_GOAL := help

.PHONY: help
help: ## Show the available targets
	@grep -hE '^[a-z][a-zA-Z0-9_-]*:.*?## ' $(MAKEFILE_LIST) | awk -F':.*?## ' '{ printf "  %-18s %s\n", $$1, $$2 }'

.PHONY: install
install: ## Install the pinned development tooling into .python-tools
	./scripts/verify --install-only

.PHONY: lint
lint: ## Run ruff over the keel's own source, scripts and tests, and the shipped scripts' syntax at the 3.11 floor
	./scripts/verify --lint-only

.PHONY: typecheck
typecheck: ## Byte-compile everything, then type-check it with mypy
	python3 -m compileall -q src scripts tests
	./scripts/verify --typecheck-only

# `.python-tools` is on the path beside `src`, because the pinned tooling is where PyYAML is: the suite
# reads YAML that nothing in `src/` does, and a test that imports it has to find the version this
# repository pinned rather than whatever the machine happens to carry.
TEST_PATH := src:.python-tools
# The suite, or a slice of it: `TESTS="test_registry test_cli"` runs those modules, `SKIP="test_registry"`
# every module but those. CI holds the gate in parallel jobs this way; `make verify` still runs the whole
# suite.
ALL_TESTS := $(patsubst tests/%.py,%,$(wildcard tests/test_*.py))
TESTS ?= $(if $(SKIP),$(filter-out $(SKIP),$(ALL_TESTS)),)
.PHONY: test
test: ## Run the keel's test suite, or a slice: TESTS="test_a test_b", or SKIP="test_a"
	$(if $(TESTS),PYTHONPATH=$(TEST_PATH):tests python3 -m unittest -v $(TESTS),PYTHONPATH=$(TEST_PATH) python3 -m unittest discover -s tests -v)

# The fast half of the suite: everything that does not generate a project, shell out, or reach the network.
# A slice that adds a test of that kind adds its module to SLOW in the same commit, because the value of
# this target is entirely in it staying quick — an increment that waits on the full suite stops being run.
# Measured 2026-10-07, not guessed: `test_upgrade` stands up an HTTP server and shells out (6.5s) and
# `test_conformance` shells out per check (2.5s), and between them they were nine of this target's twelve
# seconds while never having been listed. The rest spawn a subprocess per case. `test_captain` runs a real
# `/drive` process and waits for a wall budget to run out (23s), which is the shape of what it proves.
SLOW := test_migration_claims test_migration_merge test_package_snapshot test_generated test_quickstart_generated test_upgrade test_conformance test_target_conformance test_chart test_chart_render test_slice_scope test_surfaces test_captain test_captain_gate test_merge test_bridge test_loop test_start test_interview_page test_adopt_page test_board test_mcp test_claims test_travel test_take_over
SLOW += test_big_picture_adoption
SLOW += test_beside test_landing
SLOW += test_observe_model
SLOW += test_two_machines
SLOW += test_harbourmaster
SLOW += test_deployment_shapes
SLOW += test_goes_live
SLOW += test_design_docs
SLOW += test_clearance_evidence
SLOW += test_captain_watch
SLOW += test_captain_log
SLOW += test_harbourmaster_needs test_bridge_needs test_bridge_further_feature test_fleet_published test_lockfiles test_merge_locks test_berths_tidy test_bounded test_conflicts test_berth_made
SLOW += test_fence
SLOW += test_mender test_stop_the_line test_merge_handbacks
SLOW += test_scaffold_starts_green
SLOW += test_run_folder test_migration_manifest test_extension_projection
SLOW += test_harbourmaster_stop
# A repository and a forge per case: the person's checkout kept level with trunk, and the board saying when not.
SLOW += test_merge_level test_checkout_on_board
# A git repository and its worktrees per case, and a board served: a project deleted from a hosted board.
SLOW += test_project_removal
# A harbourmaster pass over a stream's logs: a stale question and need close themselves (#172).
SLOW += test_stale_cards
# Approve and Reject on a card, through the real captain and harbourmaster, and a board served.
SLOW += test_park_verdict test_board_settles
SLOW += test_example_map_source
# A merge in a real repository, the scope gate on a real branch and the captain run per case: the careen's feed.
SLOW += test_careen_carried
# The captain as an agent: a captain run per case, and the six captain suites run twice over.
SLOW += test_captain_agent test_captain_agent_parity test_captain_heard
# A captain run with the stand-in agent, sat out to a stage's silence bound.
SLOW += test_captain_review7
# Every order a captain gives, through the real captain program with the stand-in, a captain run per case.
SLOW += test_captain_through
# A board served, and a stand-in agent spawned per case, for the hand-over on the Next features tab.
SLOW += test_intake_card test_intake_talk test_intake_feedback test_intake_capture
# Node, once per case, reading the file `check.py` reads: the two model checkers held in step.
SLOW += test_event_names_parity
# The list of what exists, run as the command a project runs, and against a git checkout made for the case.
SLOW += test_existing_surfaces
# A git repository made per case, and a submodule cloned into two of them, to pack what `HEAD` tracks.
SLOW += test_release_tracked
# The forge profile: a probe and `forge.py` once per verb, against a stand-in served per case.
SLOW += test_forge_conformance
# Stands up boards: the start pages answered while every tool is still out (#118).
SLOW += test_machine_probe
# A harness's event through `session.py` to a stand-in extension's guard, two processes per case.
SLOW += test_guard_event test_guard_agreement test_guard_offer test_guard_seen test_guard_harnesses
# And the stage run with a stand-in session, to see it refuse a box that draws a surface nobody has seen.
SLOW += test_storyboard_unseen test_storyboard_no_surface
# A git repository and a merge per case: a project's copy of an extension losing the package's repository files.
SLOW += test_migration_withheld
# The project's own runner, started per case, to un-elect an extension and fire its `remove` hook.
SLOW += test_extension_remove
# A git repository made per case, and git itself made to refuse one, for a release that says so (#126).
SLOW += test_release_git_refuses
# The project's own guard runner per case, which fires a stand-in extension's `project` hook and its gate.
SLOW += test_guard_agreed_is_current
# A captain run per case, for a slice of a further feature: its files are under its own feature.
SLOW += test_further_feature_captain
# And a repository and a merge per case, for the same slice at its merge.
SLOW += test_further_feature_merge
# The project's clearance script, run per case, asked about a feature whose slices are on another's chart.
SLOW += test_clearance_further_feature
# Two clones and a forge, a harbourmaster pass and `try_it.py` loaded from a project: a stream's second file.
SLOW += test_stream_strays
# A git repository per case, for the worktrees the decision log reads.
SLOW += test_decisions_two_features
# `check-try.py` run in a project, for a further feature's story.
SLOW += test_further_feature_extras
# A git repository per case: the events module judged on a real slice branch (issue 168).
SLOW += test_slice_scope_events
# A git repository and a captain or a harbourmaster run per case: a seed and a demo counted at the branch's head (issue 170).
SLOW += test_seed_demo_same_head
UNIT_TESTS := $(filter-out $(SLOW),$(ALL_TESTS))
.PHONY: unit
unit: ## The fast tests only — the per-increment gate, with the slow modules left out
	$(if $(UNIT_TESTS),PYTHONPATH=$(TEST_PATH):tests python3 -m unittest $(UNIT_TESTS),@echo 'unit: no test modules yet')

# Evals are not tests: each puts a recorded moment to the captain agent through the project's own harness,
# several times, and scores the order it gives. They spend a person's tokens, so they are never part of
# `verify` and never gate a merge; the score is advice (docs/captain-evals.md). PROJECT names the project
# whose initialised harness is used, or CAPTAIN a command that stands in for the agent.
.PHONY: evals evals-rescore
evals: ## Put the recorded captain cases to the captain agent: DECISION=, N= runs, BOUND= seconds, PROJECT= or CAPTAIN=
	python3 scripts/evals.py run $(if $(DECISION),--decision $(DECISION)) --runs $(or $(N),3) --bound $(or $(BOUND),60) $(if $(PROJECT),--project "$(PROJECT)") $(if $(CAPTAIN),--captain "$(CAPTAIN)")
evals-rescore: ## Score a saved eval run again against the labels as they are now, calling no agent: RUN=
	python3 scripts/evals.py rescore "$(RUN)"

.PHONY: glossary
glossary: ## Rewrite GLOSSARY.md from the plan's vocabulary (tests/test_glossary.py holds them in step)
	python3 scripts/glossary.py

.PHONY: release check-release changelog
release: verify ## Assemble the entry, write VERSION, commit and tag. The gate first, always
	python3 scripts/tag-release.py
check-release: ## Fail when the fragments and VERSION disagree about what the next release is
	@python3 scripts/tag-release.py --check
changelog: ## Show the entry the fragments in flight would make, without writing anything
	@python3 scripts/tag-release.py --dry-run

.PHONY: shared check-shared
shared: ## Carry the modules both runtimes need from the keel into the toolkit
	python3 scripts/shared-modules.py
check-shared: ## Fail when a carried module is not what its keel source renders to
	@python3 scripts/shared-modules.py --check

.PHONY: check-rules
check-rules: ## Fail when a rule's owning passage changed, or a copy of it was added, and nobody read the copies again
	python3 scripts/rule-copies.py --check

.PHONY: skills
skills: ## Copy the toolkit's and the maintainer's skills into .claude/skills for this checkout (ignored by git)
	python3 -c "import pathlib, shutil; d = pathlib.Path('.claude/skills'); shutil.rmtree(d, ignore_errors=True); shutil.copytree('assets/toolkit/skills', d); [shutil.copytree(s, d / s.name) for s in sorted(pathlib.Path('maintainer/skills').iterdir()) if s.is_dir()]"
	@echo "skills: .claude/skills written from assets/toolkit/skills and maintainer/skills — edit those, never this copy"

.PHONY: progress
progress: ## Tick off in the plan the slices the history says are done
	python3 scripts/progress.py

.PHONY: next
next: ## What can be brought back next, and what each remaining module waits on
	python3 scripts/bring-back.py

.PHONY: executable
executable: ## Build the standalone slipwai executable
	./scripts/build-executable

.PHONY: wheel test-wheel test-executable
wheel: ## Build the keel's wheel and source distribution without cutting a release
	./scripts/build-wheel

test-wheel: wheel ## Install the wheel outside the checkout and exercise its bundled material
	@for wheel in dist/slipwai-*.whl; do python3 scripts/smoke-wheel.py "$$wheel" || exit; done

test-executable: executable ## Build it, then prove it scaffolds with Git alone
	python3 scripts/smoke-executable.py dist/slipwai$(if $(filter Windows_NT,$(OS)),.exe,) $(if $(filter Windows_NT,$(OS)),--app dist/slipwai-board.exe,$(if $(filter Darwin,$(shell uname -s)),--app dist/Slipwai.app,))

.PHONY: starters
starters: ## Materialise every starter combination under build/ for inspection
	python3 scripts/regenerate-starters.py

# Not in `verify`, and deliberately: it generates two projects, drives the interview, renders the model
# through Node and runs the full generated gate, which is a minute or two. The inner loop stops being run
# the moment it is not quick. It runs in CI on every change, which is where a page drifts from the keel.
.PHONY: test-docs
test-docs: ## Run every command the first three guide pages print, against a fresh generation
	python3 scripts/test-docs.py

.PHONY: check-structure
check-structure: ## Fail when a module imports against the declared direction, cycles, or outgrows its budget
	python3 scripts/check-structure.py
	python3 scripts/bring-back.py --check

.PHONY: parity
parity: ## A stand-in captain agent making today's choices leaves the six captain suites' deck logs as they were
	SLIPWAI_PARITY=1 PYTHONPATH=$(TEST_PATH):tests python3 -m unittest test_captain_agent_parity

.PHONY: verify
verify: lint typecheck check-structure check-shared check-release test parity ## Full local gate — the same one CI runs
	@echo
	@echo 'verify: all gates passed'

.PHONY: test-migration
test-migration: ## Prove the crossing on installed version 1 fixtures and their own gates
	PYTHONPATH=src python3 scripts/test-migration.py
