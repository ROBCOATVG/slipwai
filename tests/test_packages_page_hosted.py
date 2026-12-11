"""The Packages tab on a hosted board: the machine's administrator installs, so the tab offers nothing.

The same fixture as `test_packages_page`, with a machine policy that turns installs off and allows two
targets — the shape a hosted host's `/etc/slipwai/policy.json` has.
"""
from __future__ import annotations

import json
from unittest import mock

import checkout_packages  # noqa: F401
from test_packages_page import OFFERED, Fixture

from slipwai import chandlery_page
from slipwai.chandlery_page import page, put, sections
from slipwai.errors import GenerationError
from slipwai.index_schema import TARGET


class APolicyThatTurnsInstallsOff(Fixture):
    """A hosted board: the machine's administrator installs, so the tab offers nothing and installs nothing."""

    def setUp(self) -> None:
        super().setUp()
        path = self.home / "policy.json"
        path.write_text(json.dumps({"installs": False, "targets": ["none", "turner-azure"]}), encoding="utf-8")
        patched = mock.patch.object(chandlery_page.machine_policy, "where", lambda: path)
        patched.start()
        self.addCleanup(patched.stop)

    def test_nothing_is_offered_and_nothing_can_be_pressed(self) -> None:
        shown = page(OFFERED, "chandlery")
        self.assertEqual([row.name for rows in sections(OFFERED).values() for row in rows if not row.here], [])
        self.assertNotIn("<button class=\"go\" data-install", shown)
        self.assertNotIn("install &lt;name&gt;", shown)
        self.assertIn("administrator installs packages", shown)

    def test_an_installed_target_the_policy_does_not_allow_is_not_listed(self) -> None:
        self.install("aws", "target.json")
        self.install("turner-azure", "target.json")
        self.assertEqual([row.name for row in sections(OFFERED)[TARGET]], ["turner-azure"])

    def test_the_install_route_refuses_whatever_sent_it(self) -> None:
        with self.assertRaisesRegex(GenerationError, "administrator installs"):
            put(TARGET, "aws", accept=True)
