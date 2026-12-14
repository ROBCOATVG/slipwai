"""Try it starts a project whose Compose file holds only its own apps.

One project keeps its data in an embedded store, so its Compose file has no database and no sign-in server:
two services, both in the `app` profile. A plain `docker compose up` selects neither, says *no service
selected* and fails, and Try it stopped there.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai.assets import TOOLKIT_ROOT

AGENTS = TOOLKIT_ROOT / "scripts/agents"


def load() -> Any:
    sys.path.insert(0, str(AGENTS))
    try:
        spec = importlib.util.spec_from_file_location("try_it_backing", AGENTS / "try_it.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(AGENTS))
    return module


class BackingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.try_it = load()
        self.where = Path(tempfile.mkdtemp())

    def said(self, out: str = "", fails: bool = False) -> Any:
        def run(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            self.assertEqual(argv, ["docker", "compose", "config", "--services"])
            if fails:
                raise subprocess.CalledProcessError(1, argv)
            return subprocess.CompletedProcess(argv, 0, out, "")
        return mock.patch.object(self.try_it.subprocess, "run", side_effect=run)

    def test_a_file_whose_services_are_all_in_a_profile_has_nothing_to_start(self) -> None:
        with self.said(""):
            self.assertFalse(self.try_it.backing(self.where, {}))

    def test_a_database_or_a_sign_in_server_is_started_as_before(self) -> None:
        with self.said("postgres\nkeycloak\n"):
            self.assertTrue(self.try_it.backing(self.where, {}))

    def test_where_docker_will_not_say_the_start_is_tried_and_says_why_itself(self) -> None:
        with self.said(fails=True):
            self.assertTrue(self.try_it.backing(self.where, {}))


if __name__ == "__main__":
    unittest.main()
