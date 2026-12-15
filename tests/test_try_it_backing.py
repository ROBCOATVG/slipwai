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


class RoomTest(unittest.TestCase):
    """Two projects' Try it on one machine: the second started on the first's ports and stopped there."""

    def setUp(self) -> None:
        self.try_it = load()
        self.where = Path(tempfile.mkdtemp())
        self.home = Path(tempfile.mkdtemp())
        self.held = {6173: [501]}  # another project's web app, at the usual offset
        self.said: list[str] = []
        patches = {"HOME": self.home, "deployables": lambda: [{"name": "web", "kind": "web", "port": 5173}],
                   "alongside": lambda where: [], "listening": lambda port: self.held.get(port, []),
                   "runs_in": lambda pid, where: pid < 500, "beyond_the_gateway": lambda: [],
                   "step": lambda state, said: self.said.append(said)}
        for name, value in patches.items():
            patch = mock.patch.object(self.try_it, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        environ = mock.patch.dict(self.try_it.os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        self.try_it.os.environ.pop("TRY_IT_PORT_OFFSET", None)

    def test_it_moves_up_to_the_first_place_nobody_holds_says_so_and_stays_there(self) -> None:
        self.held[6273] = [502]
        self.try_it.make_room(self.where, {})
        self.assertEqual(self.try_it.offset(), 1200)
        self.assertEqual(self.said, ["another Try it holds the usual addresses, so this one runs 200 higher"])
        self.try_it.make_room(self.where, {})
        self.assertEqual((self.try_it.offset(), len(self.said)), (1200, 1), "kept, and not said twice")

    def test_its_own_app_on_its_port_is_not_somebody_else(self) -> None:
        self.held = {6173: [42]}
        self.try_it.make_room(self.where, {})
        self.assertEqual((self.try_it.offset(), self.said), (1000, []))

    def test_an_offset_a_person_set_is_never_moved(self) -> None:
        self.try_it.os.environ["TRY_IT_PORT_OFFSET"] = "1000"
        self.try_it.make_room(self.where, {})
        self.assertEqual((self.try_it.offset(), self.said), (1000, []))
        self.assertFalse((self.home / "ports.json").exists())

    def test_with_nowhere_free_it_stays_where_it_was_and_the_refusal_names_no_variable(self) -> None:
        self.held = {port: [501] for port in range(6173, 7200, 100)}
        self.try_it.make_room(self.where, {})
        self.assertEqual(self.try_it.offset(), 1000)
        self.assertFalse((self.home / "ports.json").exists())
        self.assertNotIn("TRY_IT_PORT_OFFSET\")", (AGENTS / "try_it.py").read_text(encoding="utf-8").split(
            "others = free_ports(where)")[1][:300])


if __name__ == "__main__":
    unittest.main()
