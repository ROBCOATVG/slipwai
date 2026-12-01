"""What a `forge.json` declares: every fault refused on the publisher's machine, each in one line.

The fifth manifest. A forge is mostly data — the hosts, the probe, the credential, the identity, the CI
dialect — so most of what can be wrong with one is wrong here, before anything is imported.
"""
from __future__ import annotations

import copy
import unittest
from typing import Any

import checkout_packages  # noqa: F401

from slipwai.forge_shape import claims, overlap, validate

WHOLE: dict[str, Any] = {
    "name": "gitea", "label": "Gitea — a forge you host", "description": "Where a repository lives",
    "kind": "forge", "core": ">=9.1,<10", "hosts": ["codeberg.org"],
    "probe": {"path": "/api/v1/version", "status": [200]},
    "credential": {"kind": "token", "env": "GITEA_TOKEN", "where": "Settings, Applications, Generate token"},
    "identity": "stored", "ci": {"dialect": "actions", "directory": ".github/workflows", "also": [".gitea/workflows"]},
    "capabilities": ["dispatch", "variables", "secrets"],
}


def changed(**fields: object) -> dict:
    """The whole manifest with `fields` set, or taken out where the value is `...`."""
    manifest = copy.deepcopy(WHOLE)
    for key, value in fields.items():
        if value is ...:
            manifest.pop(key, None)
        else:
            manifest[key] = value
    return manifest


class ShapeTest(unittest.TestCase):
    def test_a_whole_manifest_reads(self) -> None:
        validate(copy.deepcopy(WHOLE))

    def test_a_cli_credential_reads(self) -> None:
        validate(changed(credential={"kind": "cli", "tool": "gh", "check": ["gh", "auth", "status"],
                                     "sign_in": "gh auth login"}, identity="oidc"))

    def test_hosts_probe_and_capabilities_may_all_be_left_out(self) -> None:
        validate(changed(hosts=..., probe=..., capabilities=...))

    def test_every_fault_is_refused_in_one_line_naming_what_is_wrong(self) -> None:
        cases = {
            "name": changed(name=...),
            "lower-case name": changed(name="Gitea"),
            "choose no forge": changed(name="none"),
            "`kind` is `forge`": changed(kind="target"),
            "how this forge is signed in": changed(credential=...),
            "has exactly": changed(credential={"kind": "cli"}),
            "fills with the secret": changed(credential={**WHOLE["credential"], "value": "abc"}),
            "never passed in argv": changed(credential={**WHOLE["credential"], "env": "gitea token"}),
            "says `where`": changed(credential={**WHOLE["credential"], "where": " "}),
            "`check`, a non-empty list": changed(credential={"kind": "cli", "tool": "gh", "check": [],
                                                             "sign_in": "gh auth login"}),
            "`identity` is oidc or stored": changed(identity="federated"),
            "`dialect`": changed(ci={"directory": ".github/workflows"}),
            "where the CI files go": changed(ci={"dialect": "actions", "directory": "../outside"}),
            "other paths that hold CI": changed(ci={"dialect": "actions", "directory": "ci", "also": ["/etc"]}),
            "`ci` declares extra": changed(ci={"dialect": "actions", "directory": "ci", "extra": 1}),
            "host suffixes": changed(hosts=["GitHub.com"]),
            "the one GET": changed(probe={"path": "/api", "status": [200], "headers": {}}),
            "starts with `/`": changed(probe={"path": "api/v1/version", "status": [200]}),
            "HTTP statuses": changed(probe={"path": "/api", "status": [99]}),
            "which no keel reads": changed(capabilities=["pull-requests"]),
            "each once": changed(capabilities=["dispatch", "dispatch"]),
            "does not read": changed(homepage="https://example.com"),
        }
        for said, manifest in cases.items():
            with self.subTest(said):
                with self.assertRaises(ValueError) as caught:
                    validate(manifest)
                self.assertIn(said.split(" extra")[0], str(caught.exception))
                self.assertNotIn("\n", str(caught.exception))

    def test_a_suffix_claims_itself_and_every_host_under_it(self) -> None:
        self.assertTrue(claims("github.com", "github.com"))
        self.assertTrue(claims("ghe.github.com", "github.com"))
        self.assertFalse(claims("notgithub.com", "github.com"))
        self.assertTrue(overlap("github.com", "ghe.github.com"))
        self.assertFalse(overlap("github.com", "gitea.com"))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
