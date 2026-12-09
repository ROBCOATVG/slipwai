"""The seed door's Make target: on the durable store, on the event-sourced rung, and nowhere else.

A given is an event a slice's `try-it.json` appends to a log before its first step. A state-stored service keeps
no log, so the languages ship no seed script on that rung — and a target there would be one with nothing behind
it, which Try it would run and report as a broken door rather than as none.
"""
from __future__ import annotations

import unittest
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import tooling
from slipwai.project import makefile
from slipwai.selection import Selection
from slipwai.services import App

DOOR = {"seed": "run seed -- $(FILE)", "install": ""}


def service(write_model: str) -> App:
    selection = Selection({"persistence": "postgres", "write-model": write_model})
    return App("service", "apps/service", "service", "toy", "plain", 3000, selection, first=True)


class SeedTargetTest(unittest.TestCase):
    def targets(self, write_model: str) -> str:
        one = service(write_model)
        with mock.patch.object(makefile, "app_tooling", return_value=DOOR), \
                mock.patch.object(makefile, "install_step", return_value=("", "")):
            return makefile.seed_targets([one], [one])

    def test_an_event_sourced_service_on_the_durable_store_has_its_door(self) -> None:
        self.assertIn("seed-service:", self.targets("events"))

    def test_a_state_stored_service_has_none(self) -> None:
        self.assertEqual(self.targets("state"), "")

    def test_an_embedded_store_has_a_door_only_where_the_language_names_one_for_it(self) -> None:
        """poop-acheivment-chart, on SQLite: two slices built and demoed could not merge, because their
        stories gave events and the service had no door to take them through."""
        embedded = App("service", "apps/service", "service", "toy", "plain", 3000,
                       Selection({"persistence": "sqlite", "write-model": "events"}), first=True)
        for named, expected in (({"sqlite": {"seed": "run seed -- $(FILE)"}}, "sqlite"), ({}, None)):
            answers = mock.Mock()
            answers.answer.return_value = named
            with mock.patch.object(tooling, "registry", return_value=answers):
                self.assertEqual(tooling.seed_feature(embedded), expected)
        with mock.patch.object(makefile, "app_tooling", return_value=DOOR), \
                mock.patch.object(makefile, "install_step", return_value=("", "")), \
                mock.patch.object(makefile, "seed_feature", return_value="sqlite"):
            text = makefile.seed_targets([embedded], [embedded])
        self.assertIn("# backing-service:sqlite:begin", text)
        self.assertIn("seed-service:", text)
        self.assertNotIn("services-up", text, "a file the door opens needs nothing started")


if __name__ == "__main__":
    unittest.main()
