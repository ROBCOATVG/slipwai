"""The chandlery as a tab of the board: what is here, what is offered, and one press to have one.

The page is `slipwai search` and the install verbs with a document around them, so what is worth proving is
that it stays that — the rows are the index's, the installed half is the package directory's, and the button
reaches the same function the verb calls rather than a second path that stages a package its own way.

Every test here runs against an index written in this file and a package directory, a quickstart directory
and a trust store in a temporary `SLIPWAI_HOME`: a suite that asked the network would go red for somebody
else's reasons, and one that read the developer's own trust store would pass or fail by what they had
happened to accept.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import chandlery_page, quickstart
from slipwai.bridge import serve
from slipwai.catalog import reread
from slipwai.chandlery_page import BUILT_IN, page, put, sections
from slipwai.errors import GenerationError
from slipwai.index_schema import EXTENSION, FORGE, LANGUAGE, QUICKSTART, TARGET
from slipwai.language_index import Release
from slipwai.page_shell import TABS


def release(name: str, version: str = "1.0.0", kind: str = LANGUAGE, publisher: str = "ROBCOATVG",
            **fragment: object) -> Release:
    """One release as a channel lists it, carrying the whole manifest the way a published entry does."""
    whole: dict[str, object] = {"name": name, "core": ">=9.0,<10", "family": name, **fragment}
    if kind == EXTENSION:
        whole = {"key": name, "name": name.title(), "core": ">=9.0,<10", **fragment}
    return Release(name, version, f"https://example.invalid/{name}-{version}.tar.gz", "0" * 64, whole,
                   kind=kind, publisher=publisher, description=str(fragment.get("description", "")))


OFFERED = {
    "python": release("python", "1.2.0", description="Python, with FastAPI or nothing"),
    "go": release("go", "2.0.0", description="Go — modules, gofmt"),
    "codegraph": release("codegraph", kind=EXTENSION, description="A local code index"),
    "stranger": release("stranger", kind=EXTENSION, publisher="somebody-else", description="Unaccepted"),
    "aws": release("aws", kind=TARGET, description="AWS, with CDK"),
    "gitea": release("gitea", kind=FORGE, description="Gitea, over its API with a token"),
}


class Fixture(unittest.TestCase):
    """A machine of our own: a package directory, a quickstart directory and a trust store, all temporary."""

    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp())
        self.packages = self.home / "packages"
        self.packages.mkdir()
        self.quickstarts = self.home / "quickstarts"
        self.quickstarts.mkdir()
        self.patch = mock.patch.dict(os.environ, {
            "SLIPWAI_HOME": str(self.home), "SLIPWAI_LANGUAGES": str(self.packages),
            "SLIPWAI_QUICKSTARTS": str(self.quickstarts)})
        self.patch.start()
        # Registered before the environment is put back, so it runs after it: cleanups are undone in the
        # order they were made. A test that re-read the catalogue while this directory was still the one
        # named would leave every suite after it holding a catalogue of a temporary directory that is gone.
        self.addCleanup(reread)
        self.addCleanup(self.patch.stop)

    def install(self, name: str, manifest: str = "language.json", version: str = "1.0.0",
                **held: object) -> Path:
        """A package in the directory, as an install leaves one. A language carries a backend because a
        fragment without one is a fragment the merge refuses, and a refused package is not installed."""
        place = self.packages / name
        place.mkdir()
        (place / "VERSION").write_text(version + "\n", encoding="utf-8")
        backends = {name: {"label": name.title(), "targets": ["none"],
                           "options": {"event-store": ["memory"], "http": ["none"]}}}
        (place / manifest).write_text(json.dumps({"name": name, "key": name, "core": ">=9.0,<10",
                                                  "family": name, "order": 50, "backends": backends,
                                                  **held}), encoding="utf-8")
        return place

    def rows(self, kind: str) -> list:
        return sections(OFFERED)[kind]

    def named(self, kind: str) -> list[str]:
        return [row.name for row in self.rows(kind)]


class SectionsTest(Fixture):
    def test_what_is_here_comes_before_what_is_offered(self) -> None:
        """A reader's first question about a search result is whether they already have it, so the page
        answers it by where the row is before they have read a word of it."""
        self.install("python")
        self.assertEqual(self.named(LANGUAGE), ["python", "go"])
        self.assertTrue(self.rows(LANGUAGE)[0].here)
        self.assertFalse(self.rows(LANGUAGE)[1].here)

    def test_a_package_no_channel_lists_is_shown_all_the_same(self) -> None:
        """A local install is an install. A listing that dropped it would be a page disagreeing with the
        directory it is about."""
        self.install("ours", description="installed from a path")
        self.assertIn("ours", self.named(LANGUAGE))
        self.assertEqual(self.rows(LANGUAGE)[0].what, "installed from a path")

    def test_a_newer_release_is_said_on_the_installed_row(self) -> None:
        self.install("python", version="1.0.0")
        self.assertEqual(self.rows(LANGUAGE)[0].newer, "1.2.0")

    def test_an_installed_package_at_the_newest_release_says_nothing_about_versions(self) -> None:
        self.install("python", version="1.2.0")
        self.assertEqual(self.rows(LANGUAGE)[0].newer, "")

    def test_each_kind_is_read_by_the_manifest_its_own_walk_reads(self) -> None:
        """Four kinds share the package directory and are told apart by the file each carries, which is
        how the loader tells them apart too."""
        self.install("python")
        self.install("codegraph", manifest="extension.json")
        self.install("aws", manifest="target.json")
        self.install("github", manifest="forge.json")
        (self.quickstarts / "browser-app.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.named(LANGUAGE)[0], "python")
        self.assertEqual(self.named(EXTENSION)[0], "codegraph")
        self.assertEqual(self.named(TARGET)[0], "aws")
        self.assertEqual(self.named(FORGE)[0], "github")
        self.assertIn("browser-app", self.named(QUICKSTART))

    def test_the_quickstarts_the_keel_carries_are_on_the_page_with_nothing_installed(self) -> None:
        """The machine this page exists for has installed nothing yet, and the quickstarts are exactly what
        it should be offered. Before this they were shipped in the checkout, listed by no channel and saved
        in nobody's directory, so the one kind of package a beginner needs most had an empty table."""
        carried = quickstart.carried()
        self.assertTrue(carried, "the keel carries no quickstarts at all")
        rows = {row.name: row for row in self.rows(QUICKSTART)}
        for name in carried:
            with self.subTest(quickstart=name):
                self.assertIn(name, rows)
                self.assertTrue(rows[name].here, f"{name} is offered for install rather than shown as here")
                self.assertEqual(rows[name].version, BUILT_IN)
                self.assertEqual(rows[name].what, quickstart.find(name).suits)

    def test_an_extension_is_not_listed_as_a_language_it_happens_to_sit_beside(self) -> None:
        self.install("codegraph", manifest="extension.json")
        self.assertNotIn("codegraph", self.named(LANGUAGE))


class PublisherTest(Fixture):
    """The one question the terminal makes a person say out loud, asked where the person is."""

    def test_an_unaccepted_publisher_is_asked_about_on_the_row(self) -> None:
        row = next(row for row in self.rows(EXTENSION) if row.name == "stranger")
        self.assertTrue(row.asked)
        self.assertIn("accept somebody-else", page(OFFERED))

    def test_an_accepted_publisher_is_not_asked_about_again(self) -> None:
        row = next(row for row in self.rows(EXTENSION) if row.name == "codegraph")
        self.assertFalse(row.asked)

    def test_a_language_is_never_asked_about_because_its_install_does_not_ask(self) -> None:
        """Nothing on the language path calls `trust.admitted`. A box that did nothing would be the page
        claiming to have put a question it never put."""
        stranger = release("stranger-lang", publisher="somebody-else")
        row = next(row for row in sections({"stranger-lang": stranger})[LANGUAGE] if not row.here)
        self.assertEqual(row.publisher, "somebody-else")
        self.assertFalse(row.asked)


class EmptyTest(Fixture):
    """Why a table is empty is three different answers, and the page used to give one of them for all three.

    It said "no channel offers one this keel can load" where the channel simply lists none — inventing a
    compatibility problem out of an empty shelf, for somebody who would then go looking for a keel to
    upgrade.
    """

    def test_a_channel_that_lists_none_of_this_kind_says_that(self) -> None:
        from slipwai.language_index import Index
        said = page({}, "a channel", [], Index(url="u", name="a channel", releases={}))
        self.assertIn("a channel lists none yet", said)
        self.assertNotIn("can load none of them", said)

    def test_a_channel_listing_some_this_keel_cannot_load_says_that_instead(self) -> None:
        """The honest version of the old sentence, said only when it is true: the shelf is not empty, and
        nothing on it fits this keel."""
        from slipwai.language_index import Index
        held = Index(url="u", name="a channel",
                     releases={"codegraph": [release("codegraph", kind=EXTENSION)]})
        said = page({}, "a channel", [], held)
        self.assertIn("a channel lists 1", said)
        self.assertIn("can load none of them", said)

    def test_no_channel_at_all_is_not_blamed_on_the_keel(self) -> None:
        self.assertIn("no channel could be read", page({}, "", ["the index could not be reached"]))


class PageTest(Fixture):
    def test_it_is_a_tab_of_the_board_and_the_bar_says_which(self) -> None:
        self.assertIn(("/packages", "Packages"), TABS)
        self.assertIn('<a href="/packages" aria-current="page">', page(OFFERED))

    def test_every_offered_package_has_a_button_naming_its_kind(self) -> None:
        said = page(OFFERED)
        self.assertIn('data-install="go" data-kind="language"', said)
        self.assertIn('data-install="codegraph" data-kind="extension"', said)
        self.assertIn('data-install="aws" data-kind="target"', said)
        self.assertIn('data-install="gitea" data-kind="forge"', said)

    def test_an_installed_package_has_nothing_to_press(self) -> None:
        self.install("go", version="2.0.0")
        self.assertNotIn('data-install="go"', page(OFFERED))

    def test_a_channel_that_could_not_be_read_is_said_above_what_is_here(self) -> None:
        """A short listing that does not say it is short is how a person concludes a package does not
        exist when a channel was down."""
        said = page({}, "", ["the index at https://example.invalid could not be read"])
        self.assertIn("could not be read", said)
        self.assertIn("A channel could not be read", said)

    def test_a_publisher_s_own_words_are_escaped(self) -> None:
        held = {"x": release("x", kind=EXTENSION, description="<script>alert(1)</script>")}
        self.assertNotIn("<script>alert(1)</script>", page(held))


class PutTest(Fixture):
    def test_a_kind_this_board_does_not_install_is_a_refusal_and_not_a_traceback(self) -> None:
        with self.assertRaises(GenerationError) as refused:
            put("spaceship", "go", False)
        self.assertIn("not a kind of package", str(refused.exception))

    def test_an_install_with_no_package_says_so(self) -> None:
        with self.assertRaises(GenerationError):
            put(LANGUAGE, "", False)


class ServerTest(Fixture):
    def setUp(self) -> None:
        super().setUp()
        self.root = Path(tempfile.mkdtemp())
        (self.root / ".slipwai").mkdir()
        self.server = serve(self.root, "127.0.0.1", 0)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def page(self, path: str) -> str:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as answer:
            return answer.read().decode("utf-8")

    def post(self, path: str, body: dict) -> tuple[int, str]:
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}",
                                         data=json.dumps(body).encode("utf-8"),
                                         headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=5) as answer:
                return answer.status, answer.read().decode("utf-8")
        except urllib.error.HTTPError as answer:
            with answer:
                return answer.code, answer.read().decode("utf-8")

    def test_the_tab_is_served(self) -> None:
        with mock.patch.object(chandlery_page, "chandlery", return_value=(OFFERED, "a channel", [])), \
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/packages", timeout=5) as answer:
            said = answer.read().decode("utf-8")
        self.assertIn("Languages", said)
        self.assertIn('data-install="go"', said)

    def test_the_button_reaches_the_function_the_verb_calls(self) -> None:
        with mock.patch.object(chandlery_page, "put_language", return_value=["go installed"]) as called:
            code, said = self.post("/packages/install", {"kind": LANGUAGE, "name": "go"})
        self.assertEqual((code, said), (200, "go installed"))
        self.assertEqual(called.call_args.args[0], ["go"])

    def test_the_tick_box_is_what_accepts_the_publisher(self) -> None:
        with mock.patch.object(chandlery_page, "put_extension", return_value=["in"]) as called:
            self.post("/packages/install", {"kind": EXTENSION, "name": "stranger", "accept": True})
        self.assertIs(called.call_args.args[2], True)

    def test_a_refusal_is_the_line_it_is_and_not_a_traceback(self) -> None:
        code, said = self.post("/packages/install", {"kind": "spaceship", "name": "go"})
        self.assertEqual(code, 400)
        self.assertIn("not a kind of package", said)
        self.assertNotIn("Traceback", said)

    def test_a_language_installed_from_the_page_is_offered_by_the_interview(self) -> None:
        """The bug this tab arrived with. The board is one process: the catalogue was read when the server
        started, the packages tab re-reads the directory and showed the new language, and the interview's
        menus read the catalogue — so a person installed a language from one tab and could not choose it on
        the next, with nothing to do about it but restart a server they did not know they were running."""
        def lands(names: list, place: Path, **held: object) -> list[str]:
            # The checkout's own package, copied in as an install leaves one: a fragment alone would be
            # merged and then taken straight back out again, because phase 2 imports a package's Python
            # and retracts the backends of one that will not load.
            shutil.copytree(checkout_packages.PACKAGES / "toy", place / "toy")
            return ["installed toy"]

        if not (checkout_packages.PACKAGES / "toy").is_dir():
            self.skipTest("packages/toy is not checked out: git submodule update --init packages/toy")
        # The catalogue this process holds is the pinned checkout's. Read the empty directory this test
        # installs into, so that what the interview offers afterwards is what the install put there and
        # not what the suite happened to start with — and put the pinned one back on the way out.
        reread()
        self.assertNotIn('<option value="toy"', self.page("/generate"))
        with mock.patch.object(chandlery_page, "put_language", side_effect=lands):
            code, _ = self.post("/packages/install", {"kind": LANGUAGE, "name": "toy"})
        self.assertEqual(code, 200)
        self.assertIn('<option value="toy"', self.page("/generate"))

    def test_the_read_only_copy_has_no_such_tab_and_no_such_control(self) -> None:
        """The published copy is one file on somebody's Pages site. A page that offered to install
        something onto the machine serving it would be the two copies disagreeing about what they are."""
        server = serve(self.root, "127.0.0.1", 0, controls=False)
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/packages", timeout=5).close()
            self.fail("a read-only copy served the packages tab")
        except urllib.error.HTTPError as answer:
            with answer:
                self.assertEqual(answer.code, 404)


if __name__ == "__main__":
    unittest.main()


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
        self.assertNotIn("data-install", shown)
        self.assertNotIn("install &lt;name&gt;", shown)
        self.assertIn("administrator installs packages", shown)

    def test_an_installed_target_the_policy_does_not_allow_is_not_listed(self) -> None:
        self.install("aws", "target.json")
        self.install("turner-azure", "target.json")
        self.assertEqual([row.name for row in sections(OFFERED)[TARGET]], ["turner-azure"])

    def test_the_install_route_refuses_whatever_sent_it(self) -> None:
        with self.assertRaisesRegex(GenerationError, "administrator installs"):
            put(TARGET, "aws", accept=True)
