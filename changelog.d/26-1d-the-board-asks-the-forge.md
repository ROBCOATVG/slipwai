MINOR

**Cast off makes the repository on the forge your remote is on, through that forge's package, and never runs
`gh` for a remote that is not on GitHub.** The board works the forge out from `origin`: an installed forge
that claims the host, else one whose probe the host answers. That forge's `scripts/forge.py` makes the
repository (always private) and main is pushed; a missing token or sign-in is refused by name, for example
"set GITEA_TOKEN where the board runs". A remote given when a project is made, or added on the board, also
records `"forge"` in `project.json` and gives the project `scripts/forge.py`. Where no installed forge
handles the host, nothing is guessed: the board looks in the package index for a forge whose probe answers
there and says which to install (`slipwai forge install gitea`), and never installs it for you. A github.com
remote with no forge package installed works exactly as before. The keel's own Gitea call is gone; it lives
in the gitea forge package.

**Catch-up:** nothing for a project on GitHub. A project on a Gitea runs `slipwai forge install gitea`
before its next Cast off; nothing is recorded in its `project.json` until `slipwai forge use` arrives.
