# Phase 26: the forge is a package

A plan, written 2026-12-01, the day moustache-rating-app's fleet cast off onto a remote that did not exist.
The project was given a Gitea remote on the board; the keel knew how to create a repository on GitHub and
nowhere else; nothing was ever pushed; every captain's first claim is a push to `origin`, and every one of
them read the refusal as "a forge that cannot be reached" and tried again. The fix made that day
(`trunk_remote.ensure_gitea` and `ready_to_sail`, uncommitted as this is written) is a second forge written
into the keel by name. This plan is the other answer: the keel names no forge, as it names no language and
no cloud, and a forge is a package.

**Status, 2026-12-01:** 26.1a and 26.1b built (the kind, the protocol, the conformance profile and
`packages/toy-forge`); 26.1c published as `slipwai-forge-github` and `slipwai-forge-gitea`; 26.1d built (the
keel chooses a forge from `origin` and asks it through its `forge.py` at Cast off, and the keel's own Gitea
call is gone); 26.1e, 26.2a–c, 26.3d and 26.4a–c built
in the same change: **the keel side of 26.1 to 26.4 is complete.** Left: 26.3a–c in the forge and target
repositories, and 26.5.
The keel side of 26.1 to 26.4 lands as one MINOR (#183); the catalog schema
goes 9.0 to 9.1 with 26.1 and nothing an existing package answers changes. Version 1.x is not touched.

**The principle the plan serves:** a project on Gitea, and later on GitLab, gets the same fleet, the same
merge gate and the same path to production as one on GitHub, **and a project made before this phase behaves
exactly as it does today** until a person chooses otherwise. No `ci` in `harbour.json` still means `gh`. A
project with no forge chosen keeps working.

## 1. What is wrong, in the words of the code

**The forge is decided in six places, by the same line.** `"github" if host.endswith("github.com") else
"gitea"` is in `packages/aws/scripts/bootstrap.py` (`decide`), the same file in azure, both `deploy.py`
(`origin`), and the keel reads the same remote a third way in `trunk_remote.py` (`GITHUB`, `HTTPS`) and a
fourth in `delivery_facts.py` (`HOST_FORGES`, `CI_FORGES`). `deploy.py`'s own comment says why the copies
exist: "two scripts in this directory that disagreed about which forge a repository is on would be worse
than either being wrong".

**Creating a repository is written three times.** `trunk_remote.publish` (`gh repo create`, and now
`ensure_gitea`), and `ensure_repository`/`gitea`/`fetch_json`/`push` in each cloud's `bootstrap.py`. A
target that deploys nothing got none of it until game-club-manager, and only the GitHub half until today.

**The one existing plug point has no second answer.** `harbourmaster.ci_command` runs `gh run list --json
status,conclusion,headSha,workflowName,url` unless `harbour.json`'s `ci` is an argv or `"off"`. The
docstring calls the run list "a shape, not a vendor", and nothing ships that prints it for Gitea: a Gitea
project reads `unasked` at every merge unless a person writes the reader. `mender.failed_log` is `gh run
view --log-failed` and returns nothing elsewhere.

**Pointing the forge at the cloud is the target's, per forge.** `configure_github`, `ensure_environments`
(GitHub only), `configure_gitea`, `github_subject_prefix`, and `promote` (`gh workflow run` against Gitea's
dispatches API) are in each target's scripts, twice. `deploy_with` is `"oidc" if forge == "github" else
"access-key"`: a fact about the forge, decided by the cloud.

**Every CI file is an Actions workflow.** `scaffold.py` writes `.github/workflows/verify.yml`,
`event-model.yml`, `deploy.yml`, `production.yml`, `rollback.yml`. Gitea runs them as they are. Two
protocols already answer in that dialect: a language's `ci_toolchain_setup` returns Actions steps as text,
and a target's `pipeline` (`cli`, `credentials`, `registry_login`) is Actions steps too. The only GitLab
code is `project/adopted_ci.py` (`GITLAB_GATE`, `gitlab_job`), for a repository the keel did not make.

**Where it runs matters more than where it is written.** Most live forge calls run inside a generated
project, with the standard library and no slipwai: the harbourmaster, the mender, `bootstrap.py`,
`deploy.py`, the workflows. Keel-side there is `trunk_remote`, `preflight` (`"gh or GITEA_TOKEN"`),
`init_production` (installs and signs in `gh`), the survey, and the generators. Claims (`claims.py`) and
logs (`travel.py`) are git refs pushed to `origin` and are forge-neutral already; nothing opens or merges a
pull request. They are not in this plan.

## 2. The decisions

**D1. A fifth kind of package, `forge`.** `forge.json` beside `language.json`, `extension.json`,
`target.json` and the quickstart block, found by the same walk in `~/.slipwai/packages/`, refused alone in
one line, listed without importing anything. `slipwai forge list|install|check`, `slipwai package new
--kind forge`, a `[forge]` section in `import-surface.txt`. (`docs/reference/package-kinds.md` counts four
kinds today; the brief for this plan said "a fourth", counting the three with a loader.)

**D2. One implementation of each forge call, and it is the shipped script.** A forge package carries
`scripts/forge.py`, standard library only, and the project gets it at that path the way it gets a target's
`scripts/deploy.py`. The keel never speaks a forge's API itself: where it needs the forge before the
project has the file, or for a project that never got it, it runs the installed package's copy with the
project as the working directory. So `ensure_gitea` moves once, into the gitea package, and is not written
again keel-side.

**D3. The keel-side module is small on purpose.** `slipwai_forge_<name>` exports `FORGE`, checked against
`forge_protocol.Forge`, with two required members (D6). Every line of a protocol is a promise that cannot be
withdrawn, and steps 26.1 to 26.3 need nothing from the module that the manifest and the script do not
already say. It grows by optional members when 26.4 gives it something only code can answer.

**D4. The CLI is the API two packages meet on.** A target's `bootstrap.py` and a forge's `forge.py` are
written in different repositories and meet inside a project where no keel is present to hold either to a
shape. So `forge.py`'s verbs, JSON and exit codes are versioned by an integer, `contract`, kept by the same
rule as the schema: a new verb, flag or field within a contract; anything else is the next one.

**D5. The forge is chosen once and recorded in `project.json`.** `"forge": "<name>"`, beside `"target"`.
Not `harbour.json`: that file is a run's numbers, and its `ci` stays what it is, a per-harbour override of
how trunk's CI is read. Absent, nothing is assumed and every script does what it does today.

**D6. The forge is inferred from `origin`, never defaulted, and `gh` is never run for a host that is not
GitHub.** (Decided 2026-12-01, replacing "a frozen path".) With no forge recorded, the keel works it out from
`origin`: an installed forge's `hosts` (github.com claims github.com), else each installed forge's `probe`
in name order. A match is recorded in `project.json` (D5) and the project is given that package's
`scripts/forge.py`, in one commit with the change that recorded it, where the keel commits. Where no
installed forge claims the host, nothing is guessed: nothing is created on it, and Cast off and Continue
the build are refused, while `origin` has never been pushed to, saying no installed forge handles `<host>`
and what to install. The one exception is github.com with **no** forge package claiming it: that keeps
today's `gh` create-and-push in `trunk_remote` byte for byte, so every existing GitHub project behaves as
it did. It gains nothing and goes at schema 10. The keel's own Gitea code (`ensure_gitea`, `gitea`) is
**not** a fallback for a Gitea host and is deleted: with the gitea package not installed, a Gitea host is
"no installed forge claims it", and the refusal offers the package (section 3). The same holds for the
harbourmaster's `gh run list` default in 26.2: never against a remote that is not GitHub.

**D7. GitHub and Gitea share a CI dialect; a forge declares which it speaks.** The keel's generators are
the `actions` dialect and stay in the keel. A forge whose dialect is `actions` gets the files written
today, byte for byte. A second dialect is the GitLab work, and it reaches into the language and target
protocols (26.5).

**D8. Windows through Git Bash is unchanged.** `forge.py` is one stdlib file, started as `sys.executable`
by the toolkit on Windows and `python3` elsewhere (24.4), reads no `/dev/tty`, and takes a secret on
standard input.

**D9. Each forge is its own repository, as each target is.** `slipwai-forge-github` and
`slipwai-forge-gitea` (and `slipwai-forge-gitlab` when 26.5 comes), each on the package release flow,
cut, tagged and published like `slipwai-target-aws` and `slipwai-target-azure`. Not one repository for
both, and not in this one: only the toy forge that the conformance profile tests against lives here.

## 3. The forge protocol

### `forge.json`

| Field | Shape | What it is |
|---|---|---|
| `name`, `label`, `description`, `kind: "forge"`, `core` | as every manifest | `core` is `>=9.1,<10` |
| `hosts` | list of host suffixes | Remotes it claims outright: `["github.com"]`. May be empty |
| `probe` | `{"path": "/api/v1/version", "status": [200]}` or absent | Asked of an https remote's host no `hosts` row claims. Data, so the keel makes the one GET and no package code runs to list a menu |
| `credential` | `{"kind": "cli", "tool": "gh", "check": ["gh", "auth", "status"], "sign_in": "gh auth login"}` or `{"kind": "token", "env": "GITEA_TOKEN", "where": "Settings → Applications → Generate token"}` | What `preflight`, `./init` and every refusal name. Never a value |
| `identity` | `"oidc"` or `"stored"` | Whether a pipeline on this forge can become a cloud identity with no stored credential. What `deploy_with` is today |
| `ci` | `{"dialect": "actions", "directory": ".github/workflows", "also": [".gitea/workflows"]}` | The dialect the forge runs and where its files go; `also` is what else holds CI there, for the control paths |
| `capabilities` | list from `environments`, `dispatch`, `failed-log`, `pages`, `variables`, `secrets` | What `forge.py` answers beyond the two verbs every forge owes |

Two installed forges claiming one host, or two probes answering on one host, is refused naming both: nothing
chooses between them, as with a target's options.

### `FORGE`, checked by `forge_protocol.faults`

| Member | Required | What |
|---|---|---|
| `scripts` | yes | path in the project -> the package file; must hold `scripts/forge.py` |
| `tools` | yes | `(command, why, where to get it)` per tool, as a target's: `gh` for github, empty for gitea |
| `control_paths` | no | paths a slice's session may not write; absent, read from `ci` |
| `ci_files` | no, 26.4 | `(project facts) -> {path: text}` for a dialect the keel does not render |
| `pages` | no, 26.4 | the parts of the event-model workflow that publish the site |
| `renovate` | no, 26.4 | the manager name and the sentence about how the bot runs here |

`[forge]` in `import-surface.txt` starts with one line, `slipwai.forge_protocol`.

### `scripts/forge.py`, contract 1

Run from the repository's root. Reads `origin` as typed (`remote.origin.url`, never `insteadOf`), or
`--remote <url>`. Prints JSON on stdout and nothing else there. A token comes from the environment variable
the manifest names, never from argv.

| Verb | Arguments | Prints | Owed by |
|---|---|---|---|
| `describe` | | `{"contract": 1, "forge", "host", "api", "repository", "identity", "ci", "capabilities"}`; no network | every forge |
| `ensure-repo` | `[--private]` | `{"repository", "created": true\|false}`; creates only on a clear "not there" | every forge |
| `ci-runs` | `--branch <b> --limit <n>` | a list of `{"status", "conclusion", "headSha", "workflowName", "url"}` | every forge |
| `failed-log` | `--url <run url>` | the failed jobs' log, as text | `failed-log` |
| `set-variable` | `<NAME> <value> [--environment <e>]` | `{}` | `variables` |
| `set-secret` | `<NAME> [--environment <e>]`, value on stdin | `{}` | `secrets` |
| `ensure-environment` | `<name> [--branch main]` | `{"created": …}` | `environments` |
| `dispatch` | `<workflow> [--ref <r>] [--input k=v]…` | `{}` | `dispatch` |
| `oidc-subject` | | `{"issuer", "audience", "subject_prefix"}`; may ask the forge | `identity: oidc` |

**`ci-runs` is the harbourmaster's existing shape and its existing words.** `status` is `completed` or
anything else; `conclusion` is read against `GREEN = (success, skipped, neutral)` and `RED = (failure,
timed_out, startup_failure)`. A forge with other words maps them inside `forge.py`; a word it cannot map is
passed through, and the reader calls it "not a verdict", as today. Newest first; `headSha` the full commit.

**Exit codes.** 0; 1 failed, with one line on stderr ending in what fixes it; 2 usage; 3 this forge does not
do that (a caller skips, as `ensure_environments` is skipped on Gitea today); 4 the forge could not be
reached or the credential was refused, naming the credential.

### How a forge is chosen, and how it is asked

`loaded_forges.choose(root, url)`, in this order:

1. `project.json`'s `forge`, where there is one: that package, or a refusal ending on `slipwai forge
   install <name>` where it is not installed. `"none"` keeps today's paths.
2. Else the remote's host as typed (https, http, ssh or `git@host:`): an installed forge whose `hosts`
   suffix claims it.
3. Else github.com, with no forge claiming it: today's `gh` path (D6). Nothing is probed.
4. Else each installed forge's `probe`, in name order: one GET by the scheme the remote was typed with, no
   token, five seconds; an ssh remote is never probed. Two answering is refused naming both.
5. Else nothing: "No installed forge handles `<host>`". The refusal then reads the package index for forges
   that are not installed and tries their probes (and `hosts`) the same way; where one answers it says
   "git.example.dev answers as Gitea: install the gitea forge (`slipwai forge install gitea`)". With no
   index to read it says no forge was looked for and how to install one by name. **The keel never installs
   a forge itself**; the board has no forge install control yet, so the sentence names the command.

A choice is **recorded** only where a remote is newly given; a read never records. How each flow goes:

- **New project, remote given at generation.** `given()` adds `origin`, chooses, and records `forge` and
  `scripts/forge.py` without committing; `./init`'s commit carries them. After that commit the publishing
  step asks the forge `ensure-repo --private`, then pushes main. A failure is said and never fails
  generation; Cast off stays refused until it is fixed.
- **New project, no remote.** The existing card at Cast off and Continue the build asks for one;
  `add_remote` chooses, records, commits the two files on their own, then ensures and pushes.
- **A target that deploys (aws, azure).** `./init` still hands the remote to the target's own `bootstrap.py
  push` until 26.3; `given(..., deployed=url)` still chooses and records the forge.
- **Adopted repository.** The survey's `ci.forge` (`origin.FORGES`) is the proposal; confirmed and recorded
  the same way, and never overwritten. (Not built in 26.1d: `record` already refuses to overwrite.)
- **Projects made before.** Nothing changes until `slipwai forge use` (26.1e). Until then the forge is
  inferred from `origin` at each Cast off, and never recorded silently.

**The keel asks by running the installed package's `scripts/forge.py`**, not the project's copy: with the
project as the working directory, `sys.executable` (a machine `python3` in the frozen app), the login
environment (so `GITEA_TOKEN` reaches it), stdin closed, 90 seconds. `ensure-repo` always gets
`--private`; without it a forge makes the repository public. Exit codes become what people read: 0 says
"Created owner/name on host, private." when `created`; 3 (cannot create here) still pushes, in case it is
there; 4 names the manifest's `credential` and its fix ("set GITEA_TOKEN where the board runs (make a token
at Settings → Applications → Generate token)", or "sign in with `gh auth login`"); 2 says to reinstall the
forge; 1 passes on the forge's own line, which ends in the fix. Every failure stops before the push.

**A target asks by running `scripts/forge.py`.** `describe` for which forge and what identity; `set-variable`
and `set-secret` for what `configure_github`/`configure_gitea` wrote; `ensure-environment`, taking exit 3 as
"not here"; `dispatch` for promote. No `forge.py`, or `FORGE=none`: the target prints the variables for a
person to set, as `--forge none` does today.

**The toolkit asks the same way.** The harbourmaster's order is `harbour.json`'s `ci` where it is `"off"`, a
list, or `"gh"`; else `forge.py ci-runs` where `project.json` names a forge and the file is there; else
`gh`, as today.

## 4. The slices

| Slice | What | Size | Done when |
|---|---|---|---|
| 26.1a | The kind: `forge_shape`, `forge_directory` (the walk, the refusals, the `core` range), a `forges` list on the catalog, `slipwai forge list\|install\|check`, `package new --kind forge`, `[forge]` in `import-surface.txt`, schema 9.1; `package-kinds.md` says five | M | A manifest per fault refused in one line; an installed forge listed with no import; `tests/test_structure.py` holds the new section; every existing package loads on 9.1 unchanged |
| 26.1b | `forge_protocol` and a conformance profile: declaration, protocol (in a child), scripts shipped, **contract** (`forge.py describe` and `ci-runs` against a stand-in the suite serves from `http.server`, or a stub tool on `PATH`; no network, no account), version. A toy forge in-tree as the fixture | M | `python -m slipwai.conformance` passes the toy forge and names every fault of a broken one at once |
| 26.1c | The gitea package: `forge.py` with `describe`, `ensure-repo` (today's `ensure_gitea`, moved), the 1010 user-agent rule from azure's `bootstrap.py`. The github package: `describe`, `ensure-repo` through `gh` | M | Each passes conformance; `tests/test_trunk_remote.py`'s Gitea cases pass in the gitea package against the stand-in |
| 26.1d | **Built.** `loaded_forges` (`choose`, `forge_of`, `record`, `settle`, `ensure`) and `forge_offer` (the index's forges probed for a host none claims); `trunk_remote.publish` asks the chosen forge's `ensure-repo --private`, keeps `gh` only for github.com with no forge claiming it, and loses `ensure_gitea`/`gitea`; `project.json` gains `forge`; the refusal at Cast off and Continue the build names the forge's credential, or the forge to install | M | `tests/test_forge_publish.py`: a stand-in Gitea, a token, no repository, the gitea forge installed — Cast off creates it, pushes, and sails, and `gh` is never run. `tests/test_forge_offer.py`: an unclaimed host gets the offer, or with no index the by-name sentence. `tests/test_trunk_remote.py`'s GitHub cases pass unchanged; its Gitea half moved to the gitea package |
| 26.1e | **Built** (`forge_use`): records the forge or `none` (a person's word replaces a recorded one), ships `scripts/forge.py`, commits both; refused while a fleet is out (`run_folder.live`). `slipwai forge use <name>` for a project that exists: records the forge, ships `scripts/forge.py`, one commit; refuses while a fleet is out, as `migrate` does | S | A 2.1 project given `forge use gitea` reads trunk's CI through it; one not given it is byte-identical after `slipwai migrate` |
| 26.2a | **Built, keel side**: `scripts/agents/forge_ci.py` in the toolkit, and the harbourmaster's order is `harbour.json`'s `ci`, then the project's `forge.py ci-runs`, then `gh` only where `origin` is GitHub or on disk. `ci-runs` in the packages is their repositories' (gitea has it). `ci-runs` in both packages; the harbourmaster's order (section 3); gitea's reader over its Actions API | M | The trunk-CI cases of `tests/test_harbourmaster.py` pass unchanged; new cases prove the order, and a Gitea stand-in's runs read green, red and unverified |
| 26.2b | **Built, keel side**: `mender.failed_log` asks `forge.py failed-log --url` where a forge is chosen, `gh` only on GitHub, nothing otherwise. `failed-log` in both; `mender.failed_log` asks `forge.py` first and keeps `gh run view --log-failed` where there is none | S | `tests/test_mender.py` unchanged; a Gitea red hands the mender a log |
| 26.2c | **Built**: `unread_way` names the forge's own line (which names its credential), and a non-GitHub remote with no forge reads `forge_ci.no_forge`. `UNREAD_WITH_REMOTE` and the board's park name the chosen forge's credential, not `gh auth login`. The harbourmaster and the mender never run `gh` against a remote that is not GitHub: with no forge for the host they say "CI unread: no forge for `<host>`" and name the install, not `gh auth login` | S | A Gitea project with no token says `GITEA_TOKEN`; a Gitea project with no forge installed says "CI unread: no forge for `<host>`" and `slipwai forge install gitea`, and runs no `gh`; a github.com project with no forge package says what it says today |
| 26.3a | `set-variable`, `set-secret`, `ensure-environment`, `dispatch`, `oidc-subject` in github; the first two and `dispatch` in gitea | M | Each verb against the stand-in or a stub `gh`; a secret never appears in argv or a log line |
| 26.3b | aws, in its own repository: `bootstrap.py` and `deploy.py` call `scripts/forge.py`; `parse_remote`, `decide`'s forge half, `configure_*`, `ensure_environments`, `gitea`, `fetch_json`, `ensure_repository`, `origin`, `promote`'s two branches go; `deploy_with` comes from `describe`'s `identity`; `make bootstrap FORGE=` still read. `core` becomes `>=9.1,<10` | L | `test_bootstrap_provider.py`, `test_bootstrap_passphrase.py`, `test_identity_rename.py` pass unchanged (the OIDC provider and its state are the target's); `tofu plan` on a bootstrapped fixture shows no change; the scripts name no forge |
| 26.3c | azure, the same | L | The same, for its tests and its federated credential |
| 26.3d | **Built**: `generate --remote <url>` (the board passes the repository it was given) has `preflight.forge_for` choose the remote's forge, and `missing_for` asks that forge's `tools` and `credential` (`forge_needs`: GITEA_TOKEN, never `gh`, for a Gitea); a target whose `core` no longer admits 9.0 (it asks `scripts/forge.py`) is refused beside a remote no installed forge claims, ending on `forge_offer`'s install sentence; `./init` installs and signs in `gh` only where `project.json` records no forge, `github` or `none`; `package new --kind target` scaffolds a `bootstrap.py` that asks `scripts/forge.py`. Keel: `preflight.FORGE` and `init_production`'s `gh` install and sign-in read from the chosen forge's `tools` and `credential`; `target_templates` scaffolds a `bootstrap.py` that calls `forge.py`; the keel refuses to write a target that needs contract 1 into a project with a remote no forge claims, ending on the install | M | `tests/test_preflight.py` passes with no forge installed as today; with gitea chosen it asks for `GITEA_TOKEN` and never `gh` |
| 26.4a | **Built**: `scaffold.WORKFLOWS` is `loaded_forges.ci_directory()` (`.github/workflows` with no forge chosen, which is always so at generation); the fence (`scripts/fence.py`) now holds every file under `.github/` across its matrix, so a CI file that moves needs a reason. The dialect seam: `scaffold.py`, `ci_workflows`, `deploy_workflow`, `repository.py` write under the forge's `ci.directory`; a digest fence over every generated CI file across the starter matrix, as 24.1 | M | github, gitea and no-forge projects generate byte-identical CI to today; a digest that moves fails the build |
| 26.4b | **Built**: `session.control_paths()` and `mender.workflows()` add the chosen forge's `ci.directory` and `also`, read from `forge.py describe` once per process. Renovate's workflow pattern follows the recorded forge's `ci.directory` on a replay (`project_files(forge=)`), and is `.github/workflows` at generation. Control paths from the forge: `session.CONTROL_PATHS`, `need_owner`, the mender's setup-failure rule, `renovate.WORKFLOWS` | S | Unchanged for `actions`; a forge declaring another directory has it guarded |
| 26.4c | **Built**: an installed forge of that name with the `actions` dialect puts the gate under its `ci.directory`; with none installed, the table answers. `adopted_ci.gate_path` asks the installed forge and keeps its own table where none is installed | S | `tests/test_survey.py` and the adoption tests pass with no package installed |
| 26.5a | Spike, written into this plan: how a language's `ci_toolchain_setup` and a target's `pipeline` are said in a second dialect (open question 3), and what `ci-runs` means for a pipeline with stages | M | A decision and a measured size, per language repository |
| 26.5b | The gitlab package: `forge.py` over API v4 with `GITLAB_TOKEN`; group/subgroup paths; pipelines mapped to the run shape; job trace for `failed-log`; masked variables for `set-secret`; a trigger for `dispatch` | L | Conformance; the harbourmaster merges on a GitLab stand-in's green and stops on its red |
| 26.5c | `ci_files` for `gitlab-ci`: the verify gate, then the event model, then deploy, each its own row once 26.5a sizes it | L | A generated project's gate runs green on GitLab |

**Order.** 26.1 whole, then 26.2: together they are the incident's fix and need no target release. 26.3a
before 26.3b and 26.3c, which ship from their own repositories in either order; 26.3d after one of them.
26.4 can run beside 26.3. 26.5 last, and 26.5a may reorder it.

**Tests that move or change.** Out of the keel: the Gitea half of `tests/test_trunk_remote.py`, to the gitea
package (done in 26.1d). Out of each target: nothing is deleted until its replacement passes in a forge package against the
stand-in. Changed in the keel: `tests/test_structure.py` (a section, five kinds), `tests/test_package_*.py`
(`KINDS`), `tests/test_target_conformance.py`'s sibling for forges. Held unchanged as the proof of "exactly
as today": `tests/test_harbourmaster.py`, `tests/test_mender.py`, `tests/test_preflight.py`,
`tests/test_scaffold_starts_green.py`, each run with no forge package installed.

## 5. Existing projects

- **Not migrated by anything automatic.** `slipwai migrate` does not choose a forge. A 2.1 project keeps `gh`
  for trunk's CI and its target's own forge code, which stays in the scripts it was given.
- **A project on Gitea today** reads `unasked` at every merge unless its `harbour.json` carries a `ci` argv.
  `slipwai forge use gitea` is the fix, and the board offers it on the card that today says the forge could
  not be asked. It is offered, never done for the person.
- **A project that takes a new target version** (26.3b, 26.3c) gets scripts that call `forge.py`, so the
  same crossing ships it or the target's install refuses first. Its cloud state does not move: the OIDC
  provider, the role and their Terraform addresses are untouched.
- **`harbour.json`'s `ci`** keeps every meaning it has: absent, `"gh"`, an argv, `"off"`.

## 6. Risks

- **The Pages switch in `event_model.py`.** One workflow serves both forges by `github.server_url` at run
  time, so a project moved between them keeps publishing. Splitting it per forge at generation would lose
  that. 26.4 leaves the file as it is; the `pages` member is for a dialect that cannot carry the switch.
- **Environments are GitHub's alone.** The deployment branch policy `ensure_environments` writes is part of
  how production is guarded there. Exit 3 elsewhere is honest, and the target must say in its plan that
  nothing guards the environment on that forge, as `plan()` should already.
- **OIDC lives in two packages.** The forge says the issuer and subject; the trust is HCL in the target
  (`aws_iam_openid_connect_provider.github`, `github_oidc_provider_arn`, azure's federated credential).
  26.3 moves no HCL. GitLab can federate too, with another issuer and claim shape, and taking it means a
  resource address in each target that existing state must not be made to replace (open question 4).
- **Two packages, no keel between them.** A target at contract 1 beside a forge that predates a verb. Exit
  3 and `describe`'s `contract` are the whole defence; a target reads `contract` before anything else.
- **Renovate.** Its `github-actions` manager and the `.github/workflows` pattern are Actions facts, right
  for both forges today. GitLab needs the `gitlabci` manager and a different way to run the bot.
- **Gitea is not one thing.** Forgejo and Codeberg answer `/api/v1/version` too; which versions answer a run
  list, and with which words, is not verified here and is 26.2a's first hour. An ssh remote whose API host
  differs is still not asked, as `trunk_remote.HTTPS` says today.
- **`owner/name`.** `deploy.py`'s `origin` refuses a path that is not exactly two parts; GitLab's groups
  nest. Contract 1's `repository` is a path, not a pair.
- **A probe is a GET to a host a person typed.** One request, no token sent, at the moments in section 3
  and never on a listing.
- **Two releases to line up.** 26.3 is a keel MINOR and a release of each target from its own repository;
  the target's `core` floor is what stops the new scripts reaching a keel that cannot ship `forge.py`.
- **The GitHub path rots.** D6 keeps `gh` create-and-push in the keel for github.com with no forge package,
  for the 2.x line. Nothing may be added to it, and it is never reached for another host.

## 7. What this plan does not do

- **Touch 1.x**, or change what a project made before it does.
- **Open or merge pull requests.** The merge is the harbourmaster's push; nothing here adds a forge's review.
- **Move the Actions generators out of the keel.** A dialect two forges share is a format (D7).
- **Give a berth a forge credential.** The harbourmaster's process and a person's `make bootstrap` hold it.
- **Tie a project to one coding agent.** Nothing here reads or names a harness.
- **Add a user-facing word.** "Forge" is already what the board and the scripts say.

## 8. Open questions

1. **Resolved 2026-12-01: the forge is inferred from `origin`, not defaulted (D6).** Neither package is
   installed by default; github.com with no forge package keeps today's `gh` path; any other host with no
   forge claiming it is refused with an offer to install one, never guessed.
2. **Whether the module (D3) is needed before 26.4.** An extension has no keel-side Python at all. A forge
   with only a manifest and a script would promise less; it would also be the one kind with a protocol
   added later.
3. **How a second CI dialect reaches languages and targets.** Structured optional members beside
   `ci_toolchain_setup` and `pipeline` (six language repositories and two targets answer again), or the
   forge package translating Actions steps, which it cannot do for a `uses:`.
4. **OIDC beyond GitHub.** Whether a target declares the issuers it can trust, and how a new provider
   resource arrives without moving existing state.
5. **`project.json` or the clone.** A repository mirrored to a second forge has one committed `forge` and two
   remotes. Whether `forge.py` refuses on a host its package does not claim, or follows `origin`.
6. **Resolved:** `ensure_gitea` landed on main with #180 and moved to the gitea package in 26.1c; 26.1d
   deleted it from the keel. The keel keeps no Gitea call.
