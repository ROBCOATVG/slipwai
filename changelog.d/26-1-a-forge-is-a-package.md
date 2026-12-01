MINOR

**A forge is a fifth kind of package.** Where a project's repository lives and its CI runs — GitHub, a
Gitea, later a GitLab — can now arrive as a package, as a language, an extension and a cloud already do.
A forge package carries a `forge.json` (the hosts it claims, the one GET that recognises a host it does
not, the credential every refusal should name, whether a pipeline there can become a cloud identity, and
the CI dialect it runs) and a standard-library `scripts/forge.py` that is the one implementation of every
call to that forge's API. `slipwai forge list|install|remove|check` manage them, and
`slipwai package new <name> --kind forge` writes one that passes its own checks as written. Two installed
forges claiming one host are both refused, each naming the other, since nothing could choose between them.

`python -m slipwai.conformance --forge <dir>` holds a forge package to its manifest, its `FORGE`, the
scripts it ships, its version, and **contract 1**: `forge.py describe` and `ci-runs` are run against the
package's own stand-in, served on this machine, and every verb it does not claim must exit 3. No network
and no account. The catalog schema is 9.1; every language, extension and target package built for 9.0
loads unchanged, and the `[forge]` section of `import-surface.txt` promises one module,
`slipwai.forge_protocol`.

Nothing yet asks a forge anything: pushing, creating a repository and reading trunk's CI do exactly what
they did. The plan that follows is `docs/forge-plan.md`.

**Catch-up:** nothing; no project changes, and a machine with no forge installed behaves as before.
