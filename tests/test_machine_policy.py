"""A machine's policy: what a hosted board may offer, and the address a browser reaches it at.

No file is no policy, which is every machine the rest of the suite runs on — so each test here writes one
and points `machine_policy.where` at it.
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import (
    board_settings,
    harness,
    machine_card,
    machine_policy,
    post_guard,
    targets,
    tool_install,
    try_as,
    try_card,
)
from slipwai.assets import TOOLKIT_ROOT
from slipwai.board_settings import Settings
from slipwai.errors import GenerationError
from slipwai.prerequisites import BY_KEY, Found


def toolkit(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(f"policy_{name}", TOOLKIT_ROOT / f"scripts/agents/{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PolicyTest(unittest.TestCase):
    def policy(self, held: object) -> Path:
        path = Path(tempfile.mkdtemp()) / "policy.json"
        path.write_text(held if isinstance(held, str) else json.dumps(held), encoding="utf-8")
        for module in (machine_policy, self.machine):
            patched = mock.patch.object(module, "where", lambda: path)
            patched.start()
            self.addCleanup(patched.stop)
        return path

    def setUp(self) -> None:
        self.machine = toolkit("machine")

    def post(self, host: str, origin: str = "", referer: str = "") -> str:
        said = {"Host": host, "Origin": origin, "Referer": referer, "Content-Type": "application/json"}
        handler = SimpleNamespace(headers={key: value for key, value in said.items() if value},
                                  server=SimpleNamespace(server_address=("0.0.0.0", 8099)))
        return post_guard.refusal(handler)

    def test_no_file_limits_nothing(self) -> None:
        with mock.patch.object(machine_policy, "where", lambda: Path(tempfile.mkdtemp()) / "none.json"):
            self.assertEqual((machine_policy.read(), machine_policy.allowed("harnesses")), (({}, ""), None))
            self.assertTrue(machine_policy.allows("targets", "anything"))
            self.assertFalse(machine_policy.off("installs") or machine_policy.hosted())
            self.assertEqual(machine_policy.preview(5173), "http://localhost:5173")

    def test_a_list_names_what_is_allowed_and_a_missing_key_limits_nothing(self) -> None:
        self.policy({"harnesses": ["codex", "claude"], "models": {"claude": ["opus"]}, "installs": False})
        self.assertEqual(machine_policy.narrowed("harnesses", ["claude", "gemini", "codex"]), ["claude", "codex"])
        self.assertTrue(machine_policy.allows("targets", "aws"))
        self.assertTrue(machine_policy.allows_model("claude", "opus"))
        self.assertFalse(machine_policy.allows_model("claude", "haiku"))
        self.assertTrue(machine_policy.allows_model("codex", "anything"))
        self.assertTrue(machine_policy.off("installs"))
        self.assertFalse(machine_policy.off("sign_in"))

    def test_a_file_nobody_can_read_allows_nothing_and_says_why(self) -> None:
        path = self.policy("{ not json")
        self.assertIn(str(path), machine_policy.fault())
        self.assertEqual(machine_policy.allowed("harnesses"), set())
        self.assertFalse(machine_policy.allows_model("claude", "opus"))
        self.assertTrue(machine_policy.off("installs"))
        self.assertFalse(self.machine.allows_harness("claude"))

    def test_the_registry_offers_only_the_harnesses_the_policy_allows(self) -> None:
        everything = harness.acp_keys()
        self.policy({"harnesses": [everything[-1], "claude"]})
        self.assertEqual(set(harness.acp_keys()), {everything[-1], "claude"} & set(everything))
        self.assertEqual(set(harness.keys()), {everything[-1], "claude"})
        self.assertEqual({one.key for one in board_settings.launches("")}, set(harness.acp_keys()))

    def test_a_target_the_policy_leaves_out_is_on_no_list_and_is_refused(self) -> None:
        self.policy({"targets": ["none"]})
        catalog = {"backends": {"go": {"targets": ["none", "aws"]}}}
        self.assertEqual(targets.offered_backends(catalog, "none"), ["go"])
        self.assertEqual(targets.offered_backends(catalog, "aws"), [])
        with self.assertRaisesRegex(GenerationError, "`aws` target is not one .* policy allows: it allows `none`"):
            targets.check_allowed("aws")
        targets.check_allowed("none")

    def test_an_agents_models_are_narrowed_and_a_saved_one_outside_the_policy_is_not_used(self) -> None:
        self.policy({"models": {"claude": ["sonnet", "opus"]}})
        offered = [{"id": "model", "current": "haiku", "values": [{"name": n, "value": n} for n in ("haiku", "opus")]}]
        settings = Settings(models={"claude": "haiku"})
        settings.offered["claude"] = board_settings.within_policy("claude", offered)
        self.assertEqual([v["value"] for v in settings.offered["claude"][0]["values"]], ["opus"])
        self.assertEqual(board_settings.model_set(settings, "claude"), "opus")  # the agent's own is not allowed
        settings.models["claude"] = "opus"
        self.assertEqual(board_settings.model_set(settings, "claude"), "opus")
        self.assertEqual(board_settings.within_policy("codex", offered), offered)

    def test_a_post_from_the_policys_origin_is_the_boards_own(self) -> None:
        self.assertIn("not served at", self.post("board.example.org", "https://board.example.org"))
        self.policy({"origin": "https://Board.example.org/"})
        self.assertEqual(machine_policy.origin(), "https://board.example.org")
        self.assertEqual(self.post("board.example.org", "https://board.example.org"), "")
        self.assertEqual(self.post("10.0.0.5:8099", "https://board.example.org"), "")  # a gateway that rewrote Host
        self.assertEqual(self.post("board.example.org", referer="https://board.example.org/voyage"), "")
        self.assertIn("another site", self.post("board.example.org", "https://elsewhere.example.org"))
        self.assertIn("another site", self.post("10.0.0.5:8099", "null"))
        self.assertIn("not served at", self.post("elsewhere.example.org", "https://board.example.org"))

    def test_a_port_is_called_by_the_policys_name_for_it(self) -> None:
        self.policy({"preview": "https://try-{port}.example.org/"})
        self.assertEqual(machine_policy.preview(6173), "https://try-6173.example.org")
        self.assertEqual(self.machine.preview(6173), "https://try-6173.example.org")
        self.assertEqual(self.machine.host_of(self.machine.preview(6173)), "try-6173.example.org")
        self.assertTrue(machine_policy.hosted() and self.machine.hosted())

    def test_a_stage_whose_model_the_policy_leaves_out_runs_on_the_host_model(self) -> None:
        self.policy({"harnesses": ["claude"], "models": {"claude": ["opus"]}})
        models = toolkit("models")
        models.machine = self.machine
        table = {"stages": {"default": "fast", "plan": "strong"},
                 "roles": {"claude": {"fast": "haiku", "strong": "opus"}}}
        row = {"key": "claude", "name": "Claude Code", "subagentModel": {"how": "a flag"}}
        self.assertEqual(models.resolve("plan", table, row)[1], "opus")
        role, model, why = models.resolve("implement-shipwright", table, row)
        self.assertEqual((role, model), ("fast", None))
        self.assertIn("not a model this machine's policy allows", why)
        self.assertFalse(self.machine.allows_harness("codex"))

    def test_a_tool_the_machine_lacks_is_its_administrators_to_install(self) -> None:
        missing = Found(BY_KEY["node"], "missing")
        sent: list[tuple] = []
        bridge = SimpleNamespace(send=lambda *said: sent.append(said), root=Path("."))
        with mock.patch.object(tool_install, "way", return_value="archive"), \
                mock.patch.object(tool_install, "begin") as begun:
            with mock.patch.object(machine_policy, "where", lambda: Path(tempfile.mkdtemp()) / "none.json"):
                self.assertIn('data-tool="node"', machine_card.card([missing]))
                self.assertIn("and installs what is missing",
                              machine_card.lacking_line("/adopt", look=lambda tool: missing))
            self.policy({"installs": False})
            card = machine_card.card([missing])
            self.assertNotIn("data-tool", card)
            self.assertIn("Ask whoever administers this machine to install it", card)
            self.assertIn("the board installs nothing here", card)
            self.assertIn("administrator installs what is missing",
                          machine_card.lacking_line("/adopt", look=lambda tool: missing))
            self.assertTrue(machine_card.route_post(bridge, "/settings/tool", {"key": "node"}))
            begun.assert_not_called()
        self.assertEqual(sent[0][:2], (400, machine_card.LEFT_TO_ADMIN))

    def test_a_hosted_machine_hands_a_browser_one_range_of_ports(self) -> None:
        try_it = toolkit("try_it")
        try_it.machine = self.machine
        apps = {"api": {"kind": "service", "port": 8080, "selection": {"http": "rest"}},
                "web": {"kind": "web", "port": 5173}, "far": {"kind": "web", "port": 20000}}
        with mock.patch.object(try_it, "manifest", lambda: {"deployables": apps}), \
                mock.patch.dict("os.environ", {"TRY_IT_PORT_OFFSET": "1000"}):
            self.assertTrue(self.machine.previews(21000))  # no policy: every port is this machine's own
            self.assertEqual(try_it.beyond_the_gateway(), [])
            self.policy({"preview": "https://try-{port}.example.org"})
            self.assertEqual((self.machine.PREVIEW_PORTS[0], self.machine.PREVIEW_PORTS[-1]), (3000, 9999))
            self.assertTrue(self.machine.previews(6173) and not self.machine.previews(21000))
            self.assertEqual(try_it.beyond_the_gateway(), ["far on port 21000"])
            with mock.patch.object(try_it, "free_ports") as freed, self.assertRaisesRegex(RuntimeError, "3000 to 9999"):
                try_it.start_apps(Path("."), {}, {})
            freed.assert_not_called()
            del apps["far"]
            self.assertEqual(try_it.beyond_the_gateway(), [])


class OpenAsTest(unittest.TestCase):
    def test_a_sign_in_is_handed_only_into_the_running_app(self) -> None:
        app = "https://try-6173.example.org"
        self.assertTrue(try_as.within(app, app) and try_as.within(app, f"{app}/orders/7?slice=AC1"))
        for elsewhere in ("https://try-6173.example.org.evil.test/", "https://evil.test/", f"{app}/x#y", ""):
            self.assertFalse(try_as.within(app, elsewhere), elsewhere)
        self.assertFalse(try_as.within("", "/anything"))
        self.assertRegex(try_as.address(f"{app}/a", '{"access_token":"t"}'), rf"^{app}/a#handed-sign-in=[\w-]+$")

    def test_the_cards_links_open_the_app_signed_in_only_where_it_takes_that(self) -> None:
        there = "http://localhost:6173/orders/7"
        self.assertEqual(try_card.opened_as({}, "ana", there), there)
        self.assertEqual(try_card.opened_as({"hands_sign_in": True}, "", there), there)
        link = try_card.opened_as({"hands_sign_in": True, "seat": "hVn0"}, "ana", there)
        self.assertEqual(link, "/try/as?who=ana&to=http%3A%2F%2Flocalhost%3A6173%2Forders%2F7&seat=hVn0")
        state = {"hands_sign_in": True, "url": "http://localhost:6173", "people": [{"username": "ana", "name": "Ana"}]}
        self.assertIn("Open as them", try_card.people_html(state))
        self.assertNotIn("Open as them", try_card.people_html({**state, "hands_sign_in": False}))


if __name__ == "__main__":
    unittest.main()
