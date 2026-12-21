"""`.github/workflows/deploy.yml`: build once, push by digest, apply staging, smoke, apply production, smoke.
`.github/workflows/production.yml`: started by hand, promote what staging is running.
`.github/workflows/rollback.yml`: started by hand, `make rollback` in the environment named, then smoke.

Only under a production target. The deploy starts when `verify` has passed on `main`, not when the push
lands: it is a `workflow_run` of `verify.yml`, so the two cannot run side by side and a commit the gate
failed is never applied. Every job checks out the commit that run verified (`workflow_run.head_sha`) rather
than whatever `main` points at by the time the job starts, and `scripts/deploy.py` reads the commit from the
checkout, so the images it resolves are that commit's.

The build job installs each language family's toolchain the way `verify.yml` does, plus whatever image
builder the families need. Every job becomes the deploy role one of two ways: on GitHub with the
repository's short-lived OIDC token and no stored credential; on a forge without OIDC federation (Gitea)
with the access key or client secret `make bootstrap` stored as a repository secret. The deploy jobs run
the same `make deploy` a person would, in order, each proved by `make smoke` before the next begins; they
need nothing from the build job, because `scripts/deploy.py` resolves the commit's images from the registry
by tag.

The production job is the one part of that a project can decline. `make bootstrap` asks whether to
auto-promote to production and writes the answer to the forge as `AUTO_PROMOTE`; that job runs unless it
reads `false` — the test is `!=` rather than `==` so a repository generated before this existed, which has
no such variable, keeps deploying production exactly as it did. Without auto-promotion, staging still
deploys on every green push and production waits for `production.yml`:
started by hand or by `make promote`, it resolves the commit staging is running, checks *that* out, and
deploys it. So production is only ever given images staging has already run, whichever way it is reached,
and no laptop ever applies it.
"""
from __future__ import annotations

from ..deployment_shapes import row
from ..images import KO_VERSION, PACK_VERSION, tools_needed
from ..loaded_targets import answer
from ..services import App, backends_of, families_of, services_of, web_apps
from ..target_protocol import PIPELINE
from .ci_workflows import NODE_SETUP, toolchain_setup

TOFU_VERSION = "1.12.6"

# The commit `verify` passed, which is not always the head of `main` by the time this job starts: a second
# push may have landed, and its own verify run will bring its own deploy.
CHECKOUT = """      - uses: actions/checkout@v6
        with:
          ref: ${{ github.event.workflow_run.head_sha }}
"""

TOOL_SETUPS = {
    "pack": f"      - uses: buildpacks/github-actions/setup-pack@v6.1.0\n        with:\n          pack-version: {PACK_VERSION.lstrip('v')}\n",
    "ko": f"      - uses: ko-build/setup-ko@v0.10\n        with:\n          version: {KO_VERSION}\n",
}

# Everything in these three workflows that is one cloud's rather than every project's is the target's own
# `pipeline`: the CLI a runner may not ship, how a job becomes the deploy identity, how it signs in to the
# image registry, and what the stacks and `scripts/deploy.py` read out of the environment. The shape around
# them is the promise and not the cloud — `verify` passes on `main`, one apply at a time, apply then smoke,
# production behind `AUTO_PROMOTE`, a rollback that re-applies the release before — so a second cloud
# answers five strings and rewrites none of this file.
# The one credential in a deploy that the cloud did not issue: the Auth0 tenant's, which `infra/service/
# auth0.tf` is applied with. Added to the workflow environment only for a project that answered an identity
# axis with Auth0 — an empty `AUTH0_DOMAIN` in every other project's workflow would read as configuration
# and do nothing, which is the one thing a generated file here may never be. `tofu` takes all three from the
# environment, so no step passes them and no log line can carry the secret.
AUTH0_ENVIRONMENT = (
    "  AUTH0_DOMAIN: ${{ vars.AUTH0_DOMAIN }}\n"
    "  AUTH0_CLIENT_ID: ${{ vars.AUTH0_CLIENT_ID }}\n"
    "  AUTH0_CLIENT_SECRET: ${{ secrets.AUTH0_CLIENT_SECRET }}\n"
)

# What this pipeline is, in its own words, which is not the same pipeline on both shapes: a liner builds once
# and walks the commit through staging to production, and a skiff has one environment to reach. So the two
# are written out whole and the shape picks one. The liner's was assembled and the skiff's cut back out of
# the result by searching for the wording of a comment, which is a line that stops working the day somebody
# improves the wording — and stops by raising from the middle of a generation rather than by failing a test.
DEPLOY_HEADERS = {
    "liner": """name: deploy
# Every commit that passes `verify` on main goes all the way to production, in one pipeline: build once, push
# by digest, apply staging, prove it, apply production, prove it. The gate is `verify`: this workflow starts
# when that one completes on main, and only goes on if it passed, so the deploy never runs beside the gate
# or ahead of it. There is no approval step, and no second pipeline for a hotfix, because this is the only
# path. Every job checks out the commit `verify` passed, not the head of main at the time the job starts.
""",
    "skiff": """name: deploy
# Every verified main commit builds immutable images, deploys the one production
# environment and proves its endpoint. Every job checks out the verified commit.
""",
}


def pipeline(target: str) -> dict[str, str]:
    """The five parts of these workflows that are this target's. The job around them is this module's."""
    return dict(answer(target, PIPELINE, default={}))


def waiting(target: str, job: str, condition: str = "") -> str:
    """A job's `name:` and `if:` lines, holding it until the forge has been pointed at the cloud.

    A project is pushed before its cloud is ready as often as after — a landing zone someone else owns, an
    account not yet opened — and `make bootstrap` is what writes the repository variables every sign-in
    reads. Until then each deploy failed at the sign-in, on every push to `main`, and the harbourmaster
    holds all merges while any run on trunk is red: the fleet could land nothing for want of a cloud.

    So the first job of each pipeline asks for the variable the target names as `configured`, and is
    skipped whole while it is empty; the jobs after it need it and are skipped with it, and the run reads
    *skipped*, which the harbourmaster counts as green. The name says why, on the run's own page. `vars`
    is offered to a job's `if:` and `name:` (`secrets` is offered to neither), and an unset variable reads
    as the empty string. A target that names no such variable gets exactly the lines it always had.
    """
    variable = pipeline(target).get("configured")
    if not variable:
        return f"    if: {condition}\n" if condition else ""
    ready = f"vars.{variable} != ''"
    # No colon in it: the `name:` value is a plain YAML scalar, and `: ` inside one ends the file's parse.
    reason = f"{job} (skipped until make bootstrap sets {variable} on this repository)"
    return (f"    name: ${{{{ {ready} && '{job}' || '{reason}' }}}}\n"
            f"    if: {f'{condition} && ' if condition else ''}{ready}\n")


def proved(target: str, environment: str) -> str:
    """The last steps of every job that deploys: the smoke test, and in production what a failure there does.

    Production is where a failure is somebody's, and with no test environment it is the first place one shows, so
    the release before goes back by itself and the run stays red. In staging nothing is put back: a broken test
    environment is what there is to look at, and the production job needs this one, so nothing goes past it.

    Only for a target that says its `make smoke` can be taken at its word (`rolls_back`): one that asks a sleeping
    environment once would have the pipeline put back releases that work. `make rollback` fails where there is
    nothing earlier, which is a first release, and says so.
    """
    smoke = f"make smoke URL=$(make -s url ENV={environment})"
    if environment != "production" or not pipeline(target).get("rolls_back"):
        return f"      - run: {smoke}\n"
    return f"""      - id: smoke
        run: {smoke}
      # The run stays failed. The next push to main deploys forward again.
      - name: Put back the last release that worked
        if: failure() && steps.smoke.outcome == 'failure'
        run: |
          make rollback ENV={environment}
          {smoke}
"""


def deploy_job(
    environment: str, needs: str, web: bool, target: str, condition: str = "", *, registry: bool = False,
) -> str:
    # The site is built in the deploy job rather than the build job because the bundler bakes the build's
    # environment into the bundle, and where there is a customer login those are the environment's.
    #
    # `registry` is the deployment row's `registry_at_deploy`: whether this shape's `make deploy` itself
    # reaches the image registry. A liner's does not — it applies, and the migration is a task the stack
    # declares, which pulls its own image with the platform's credentials — so the registry sign-in belongs
    # to the build job alone and nothing here asks for it. A shape whose deploy *is* the migration needs it
    # in this job, and a job that signs in to a registry it never touches is configuration doing nothing.
    cloud = pipeline(target)
    node = NODE_SETUP if web else ""
    gate = f"    if: {condition}\n" if condition else ""
    login = cloud["registry_login"] if registry else ""
    return f"""
  {environment}:
    needs: {needs}
{gate}    runs-on: ubuntu-latest
    environment: {environment}
    steps:
{CHECKOUT}{cloud['cli']}      - uses: opentofu/setup-opentofu@v2
        with:
          tofu_version: {TOFU_VERSION}
{node}{cloud['credentials']}{login}      - run: make deploy ENV={environment}
{proved(target, environment)}"""


def cloud_environment(target: str, auth0: bool) -> str:
    """The workflow-level environment for this target, plus the Auth0 tenant's when the project uses one."""
    return pipeline(target)["environment"] + (AUTH0_ENVIRONMENT if auth0 else "")


def deploy_workflow(apps: list[App], target: str, auth0: bool, shape: str = "liner") -> str:
    services = services_of(apps)
    families = families_of(apps)
    setups = "".join(
        toolchain_setup([s for s in services if s.language == family]) for family in families
    )
    tools = "".join(TOOL_SETUPS[tool] for tool in tools_needed(backends_of(apps)))
    cloud = pipeline(target)
    web = bool(web_apps(apps))
    # Whether the job that runs `make deploy` has to be signed in to the image registry is the deployment
    # row's to say, because it follows from how that shape migrates and nothing here can know that. A shape
    # with no one-off task to migrate in builds and pushes a bounded migration wrapper from inside `make
    # deploy`, and without the login every deploy of such a shape ends in `no basic auth credentials`.
    choice = row(target, shape) or {}
    at_deploy = bool(choice.get("registry_at_deploy"))
    deployment = (deploy_job("production", "build", web, target, registry=at_deploy) if shape == "skiff" else
                  deploy_job("staging", "build", web, target, registry=at_deploy)
                  + deploy_job("production", "staging", web, target, condition="vars.AUTO_PROMOTE != 'false'",
                               registry=at_deploy))
    result = (
        DEPLOY_HEADERS[shape]
        + """on:
  workflow_run:
    workflows:
      - verify
    types:
      - completed
    branches:
      - main
permissions:
  id-token: write
  contents: read
# One deploy at a time, never cancelled: a cancelled apply is the one state this pipeline cannot reason about.
concurrency:
  group: deploy
  cancel-in-progress: false
env:
"""
        + cloud_environment(target, auth0)
        + "jobs:\n  build:\n"
        + waiting(target, "build", "github.event.workflow_run.conclusion == 'success'")
        + """    runs-on: ubuntu-latest
    steps:
"""
        + CHECKOUT
        + setups
        + tools
        + cloud["build_cli"]
        + cloud["credentials"]
        + cloud["registry_login"]
        + """      - run: make build push
"""
        + deployment
    )
    return result


def promotion_workflow(web: bool, target: str, auth0: bool) -> str:
    """`production.yml`: promote to production the commit staging is running.

    The path production takes when `AUTO_PROMOTE` reads `false`, and the way it is created in the first
    place — a project that does not auto-promote has no production until this has run once. Started from the Actions tab or by
    `make promote`, which is the same dispatch made from a laptop.

    It resolves before it deploys, and that order is the point: the first checkout is only there to run
    `scripts/deploy.py promoting`, which reads staging's release record and answers with the commit staging
    is actually running. The second checkout is *that* commit, so `make deploy` builds the site from it and
    `scripts/deploy.py` resolves its images from the registry by tag — the same digests staging ran, never a
    rebuild of whatever `main` has become since. Given a commit explicitly, `promoting` refuses any that
    staging has no release record for, so this cannot be the way an unproved commit reaches production.

    No build job and no image builder, for the reason `rollback.yml` has none: the images already exist. The
    site is rebuilt because a bundle is not an image — the bundler bakes this environment's values into it — which
    is why Node is set up here where there is a browser app.
    """
    cloud = pipeline(target)
    node = NODE_SETUP if web else ""
    return f"""name: production
# Deploy production with the commit staging is running. This is how production is reached in a project whose
# `AUTO_PROMOTE` variable reads `false` — `deploy.yml` stops at staging there — and it is how production is
# created in the first place, since nothing applies that workspace until this runs. It is also available to a
# project that does auto-promote, where it is a way to put production back onto what staging has.
#
# Nothing is built. The commit is resolved from staging's own release record, checked out, and deployed from
# the images already in the registry, so production is only ever given what staging has already run.
on:
  workflow_dispatch:
    inputs:
      commit:
        description: The commit to promote; the default is the one staging is running now
        required: false
        type: string
permissions:
  id-token: write
  contents: read
# The deploy's group: this queues behind an apply in flight rather than crossing it, and a push to main
# arriving mid-promotion queues in turn.
concurrency:
  group: deploy
  cancel-in-progress: false
env:
{cloud_environment(target, auth0)}jobs:
  promote:
{waiting(target, "promote")}    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v6
{cloud['cli']}{cloud['credentials']}      # What staging is running, from its release record — or the commit asked for, refused unless
      # staging has run it. The `promoting` verb prints that one line and nothing else.
      - id: promoting
        env:
          COMMIT: ${{{{ inputs.commit }}}}
        run: |
          sha=$(python3 scripts/deploy.py promoting staging "$COMMIT")
          echo "promoting $sha"
          echo "sha=$sha" >> "$GITHUB_OUTPUT"
      # The commit itself, replacing the checkout above: `make deploy` reads the commit from the checkout,
      # so everything below this line is that commit's.
      - uses: actions/checkout@v6
        with:
          ref: ${{{{ steps.promoting.outputs.sha }}}}
      - uses: opentofu/setup-opentofu@v2
        with:
          tofu_version: {TOFU_VERSION}
{node}      - run: make deploy ENV=production
{proved(target, "production")}"""


def rollback_workflow(target: str, auth0: bool, shape: str = "liner") -> str:
    # Nothing is built and no toolchain is installed: a rollback promotes images that already ran here, and
    # the site comes back from the copy of index.html `make deploy` kept. The same concurrency group as the
    # deploy, so it waits for an apply in flight rather than crossing it.
    #
    # The environments offered are the shape's, from the same row the deploy workflow and the Makefile are
    # written from. Hard-coded, this was the one workflow a skiff owner could start against an environment
    # the project has never had — a run that gets as far as `make rollback ENV=staging` and fails inside a
    # workspace that does not exist. A target with no deployment rows keeps the two it always had.
    cloud = pipeline(target)
    choice = row(target, shape) or {}
    environments = choice.get("environments") or ("staging", "production")
    options = "".join(f"          - {name}\n" for name in environments)
    return f"""name: rollback
# Started by hand, from the Actions tab, when a release is wrong: re-apply the release before the current one
# in the environment named — the previous digests, and the previous index.html where there is a site — then
# prove it with `make smoke`. It shares the deploy's concurrency group, so it queues behind an apply in flight
# and a push to main arriving mid-rollback queues in turn. A rollback buys time, it does not pin: the next
# push to main deploys forward again, so fix or revert on main and let the pipeline carry it.
on:
  workflow_dispatch:
    inputs:
      environment:
        description: The environment to roll back
        type: choice
        required: true
        options:
{options}permissions:
  id-token: write
  contents: read
concurrency:
  group: deploy
  cancel-in-progress: false
env:
{cloud_environment(target, auth0)}jobs:
  rollback:
{waiting(target, "rollback")}    runs-on: ubuntu-latest
    environment: ${{{{ inputs.environment }}}}
    steps:
      - uses: actions/checkout@v6
{cloud['cli']}      - uses: opentofu/setup-opentofu@v2
        with:
          tofu_version: {TOFU_VERSION}
{cloud['credentials']}      - run: make rollback ENV=${{{{ inputs.environment }}}}
      - run: make smoke URL=$(make -s url ENV=${{{{ inputs.environment }}}})
"""
