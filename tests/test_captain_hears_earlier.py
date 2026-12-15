"""A captain's agent is handed the conversation so far with each new message, since it remembers none of it."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

import checkout_packages  # noqa: F401

from slipwai import talk
from slipwai.assets import TOOLKIT_ROOT


def captain_module() -> object:
    place = str(TOOLKIT_ROOT / "scripts/agents")
    sys.path.insert(0, place)
    try:
        spec = importlib.util.spec_from_file_location("captain_under_test", Path(place) / "captain.py")
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(place)


class EarlierTest(unittest.TestCase):
    def test_what_was_said_before_goes_with_the_next_message_and_the_message_itself_does_not(self) -> None:
        captain = captain_module()
        home = talk.place(Path(tempfile.mkdtemp()), "ORD")
        first = talk.send(home, "say", "hold the basket work")
        talk.note(home, "delivered", id=first["id"], mode="wait")
        talk.note(home, "reply", to=first["id"], text="Held: ORD-02 is paused.")
        second = talk.send(home, "say", "and start the invoice")
        before = captain.said_before(home, str(second["id"]))  # type: ignore[attr-defined]
        self.assertEqual([(one["text"], one.get("you answered")) for one in before],
                         [("hold the basket work", "Held: ORD-02 is paused.")])
        self.assertEqual(captain.said_before(home, str(first["id"]))[0]["text"],  # type: ignore[attr-defined]
                         "and start the invoice")

    def test_only_the_last_few_are_handed_over(self) -> None:
        captain = captain_module()
        home = talk.place(Path(tempfile.mkdtemp()), "ORD")
        for number in range(14):
            talk.send(home, "say", f"message {number}")
        before = captain.said_before(home, "none")  # type: ignore[attr-defined]
        self.assertEqual(len(before), captain.EARLIER)  # type: ignore[attr-defined]
        self.assertTrue(all(one["text"].startswith("message ") for one in before))


if __name__ == "__main__":
    unittest.main()
