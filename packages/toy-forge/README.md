# toy-forge

A slipwai forge package, and **it is not a real forge.** It is the fixture the conformance suite's forge
profile is proved against in the keel's own gate (`tests/test_forge_conformance.py`), as `packages/toy` is
for a language. It is what `slipwai package new toy-forge --kind forge` writes, with its manifest filled in
and the publisher's scaffolding (`Makefile`, CI workflow) left out, because the keel's gate runs it.

`scripts/forge.py` speaks a small made-up HTTP API — `GET /api/repos/<owner>/<name>`, `POST /api/repos`,
`GET /api/repos/<owner>/<name>/runs` — which `conformance/stand-in.json` answers. A forge package for a real
forge starts from this one: replace the three calls with the forge's own, and the stand-in's routes with
what the forge answers, keeping `slipwai package check .` green as you go.

## What is here

| Path | What it is |
|---|---|
| `forge.json` | The manifest: the hosts it claims outright, the probe for any other, the credential every refusal names, the identity a pipeline here can take, the CI dialect and directory, and the capabilities beyond the three owed verbs |
| `slipwai_forge_toy_forge/__init__.py` | `FORGE`: the scripts a project is given and the tools they need |
| `scripts/forge.py` | Contract 1, standard library only: `describe`, `ensure-repo`, `ci-runs`; every other verb exits 3 |
| `conformance/stand-in.json` | What the forge answers, served by the suite from `http.server` on `127.0.0.1` |

## Checking it

```sh
python -m slipwai.conformance --forge packages/toy-forge
```

The manifest, `FORGE`, the scripts it ships, and the **contract**: `forge.py describe` and `ci-runs` run
against the stand-in, and each unclaimed verb held to exit 3. No network and no account.
