MINOR

**`slipwai forge use <name>` chooses a project's forge, and the harbour reads trunk's CI on that forge, not
always with `gh`.** In a project, `slipwai forge use gitea` records the forge in `project.json`, gives the
project the forge's `scripts/forge.py`, and commits both. `slipwai forge use none` says the project has no
forge. While a fleet is out, the command is refused. From the next merge, the harbourmaster reads trunk's CI
through `scripts/forge.py ci-runs`, and the mender gets a failed run's log through `failed-log`. A remote that
is not on GitHub, with no forge chosen, is never asked with `gh`. It reads "CI unread: no forge for
<host>", and the message names the install, not `gh auth login`. Wherever a chosen forge says its CI lives,
that place is guarded as `.github/workflows` is.

`./init` no longer installs or signs in `gh` for a project whose recorded forge is not GitHub. A new target
from `slipwai package new --kind target` gets a `bootstrap.py` that asks `scripts/forge.py` and names no
forge. An adopted repository's gate goes where its installed forge keeps CI.

**Catch-up:** nothing for a project on GitHub, or for one with `"ci"` set in `harbour.json`; both read CI as
before. A project on a Gitea runs `slipwai forge install gitea` and then `slipwai forge use gitea`.

**`slipwai generate --remote <url>` asks that remote's forge what this machine needs.** The board passes the
repository it was given. For a Gitea remote, a target that deploys is checked for `GITEA_TOKEN`, never for
`gh`. A target that asks its forge through `scripts/forge.py` is refused beside a remote no installed forge
handles, and the refusal names the forge to install. On a migration, Renovate's workflow pattern follows the
recorded forge's CI directory.
