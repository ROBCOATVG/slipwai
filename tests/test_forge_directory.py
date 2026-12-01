"""The forge loader, its install and its verb: a forge on disk, read for its manifest, imported for `FORGE`.

Each refusal is one line naming the forge, as every kind's is; a listing imports nothing; two forges claiming
one host are both refused, each naming the other; and the protocol names every fault of a `FORGE` at once.
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import cli_forge
from slipwai.catalog import FORGES, PACKAGES, TARGETS
from slipwai.errors import GenerationError
from slipwai.forge_directory import ForgePackage, forget, import_package, read
from slipwai.forge_install import install, remove
from slipwai.forge_protocol import SCRIPTS, TOOLS, Forge, ForgeMember, faults
from slipwai.language_directory import Refused
from slipwai.language_directory import read as read_languages

MODULE = '''from slipwai.forge_protocol import SCRIPTS, TOOLS, Forge

FORGE = Forge(name="@NAME@", answers={SCRIPTS: {"scripts/forge.py": "scripts/forge.py"}, TOOLS: ()})
'''


def forge(root: Path, name: str = "harbour", module: str = MODULE, **fields: object) -> Path:
    """One forge package on disk, whole unless the caller says otherwise."""
    place = root / name
    package = place / f"slipwai_forge_{name.replace('-', '_')}"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(module.replace("@NAME@", name), encoding="utf-8")
    (place / "scripts").mkdir()
    (place / "scripts/forge.py").write_text("print('{}')\n", encoding="utf-8")
    manifest: dict[str, object] = {
                "name": name, "label": f"{name} — a forge", "description": "Where a repository lives",
                "kind": "forge", "core": ">=9.1,<10", "hosts": [f"{name}.example"],
                "credential": {"kind": "token", "env": "HARBOUR_TOKEN", "where": "Settings"},
                "identity": "stored", "ci": {"dialect": "actions", "directory": ".github/workflows"}}
    manifest.update(fields)
    (place / "forge.json").write_text(json.dumps(manifest), encoding="utf-8")
    return place


class WalkTest(unittest.TestCase):
    def setUp(self) -> None:
        self.area = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.area, True)

    def test_a_forge_is_read_and_another_kind_is_skipped_not_refused(self) -> None:
        forge(self.area)
        (self.area / "cumulus").mkdir()
        (self.area / "cumulus/target.json").write_text("{}", encoding="utf-8")
        found, refusals = read(self.area, "9.1")
        self.assertEqual([one.name for one in found], ["harbour"])
        self.assertEqual(refusals, [])

    def test_a_language_walk_skips_a_forge_rather_than_refusing_it(self) -> None:
        forge(self.area)
        found, refusals = read_languages(self.area, "9.1")
        self.assertEqual((found, refusals), ([], []))

    def test_a_manifest_fault_is_one_line_naming_the_forge(self) -> None:
        forge(self.area, identity="federated")
        found, refusals = read(self.area, "9.1")
        self.assertEqual(found, [])
        self.assertEqual(len(refusals), 1)
        self.assertTrue(refusals[0].startswith("forge harbour ("), refusals[0])
        self.assertIn("`identity`", refusals[0])
        self.assertNotIn("\n", refusals[0])

    def test_a_core_range_this_keel_does_not_speak_is_refused_naming_both_versions(self) -> None:
        forge(self.area, core=">=10.0,<11")
        _, refusals = read(self.area, "9.1")
        self.assertIn("needs core schema >=10.0,<11, and this core speaks 9.1", refusals[0])
        self.assertIn("upgrade", refusals[0])

    def test_a_name_that_is_not_its_directory_is_refused(self) -> None:
        place = forge(self.area)
        manifest = json.loads((place / "forge.json").read_text(encoding="utf-8"))
        (place / "forge.json").write_text(json.dumps({**manifest, "name": "other"}), encoding="utf-8")
        _, refusals = read(self.area, "9.1")
        self.assertIn("its directory is harbour", refusals[0])

    def test_two_forges_claiming_one_host_are_both_refused_each_naming_the_other(self) -> None:
        forge(self.area, "harbour", hosts=["github.com"])
        forge(self.area, "quay", hosts=["ghe.github.com"])
        forge(self.area, "wharf", hosts=["wharf.example"])
        found, refusals = read(self.area, "9.1")
        self.assertEqual([one.name for one in found], ["wharf"])
        self.assertEqual(len(refusals), 2)
        harbour, quay = sorted(refusals)
        self.assertIn("claims ghe.github.com, which forge quay also claims", harbour)
        self.assertIn("which forge harbour also claims", quay)
        self.assertIn("forge remove", harbour)

    def test_listing_imports_nothing(self) -> None:
        """A module that would fail to import is still listed: a listing never runs a forge's code."""
        forge(self.area, module="raise SystemExit('imported')\n")
        forget("slipwai_forge_harbour")
        found, refusals = read(self.area, "9.1")
        self.assertEqual(([one.name for one in found], refusals), (["harbour"], []))
        self.assertFalse("slipwai_forge_harbour" in sys.modules)


class ImportTest(unittest.TestCase):
    def setUp(self) -> None:
        self.area = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.area, True)

    def package(self, module: str) -> ForgePackage:
        place = forge(self.area, module=module)
        return ForgePackage("harbour", place, json.loads((place / "forge.json").read_text(encoding="utf-8")))

    def test_a_whole_forge_imports(self) -> None:
        self.assertEqual(import_package(self.package(MODULE)).name, "harbour")

    def test_an_import_that_raises_is_one_refusal(self) -> None:
        with self.assertRaises(Refused) as caught:
            import_package(self.package("raise RuntimeError('broken')\n"))
        self.assertIn("slipwai_forge_harbour failed to import", str(caught.exception))

    def test_no_forge_and_a_wrong_name_are_refused(self) -> None:
        for module, said in (("X = 1\n", "has no FORGE"),
                             (MODULE.replace('name="@NAME@"', 'name="quay"'), "its FORGE is quay")):
            with self.subTest(said), self.assertRaises(Refused) as caught:
                import_package(self.package(module))
            self.assertIn(said, str(caught.exception))
            shutil.rmtree(self.area / "harbour")

    def test_every_protocol_fault_is_named_at_once(self) -> None:
        answers: dict[Any, object] = {SCRIPTS: {"scripts/deploy.py": "x"}, TOOLS: (("gh",),), "extra": 1,
                                      ForgeMember("odd", False, str, ""): "x"}
        found = faults(Forge("Harbour", answers))
        self.assertTrue(any("lower-case name" in line for line in found), found)
        self.assertTrue(any("without scripts/forge.py" in line for line in found), found)
        self.assertTrue(any("tools row" in line for line in found), found)
        self.assertTrue(any("not a protocol member: 'extra'" in line for line in found), found)
        self.assertEqual(faults(Forge("harbour", {})), ["forge harbour is missing scripts (path in the project -> "
                                                        "the package file; holds scripts/forge.py)",
                                                        "forge harbour is missing tools ((command, why, where to get "
                                                        "it) per tool; may be empty)"])


class InstallTest(unittest.TestCase):
    def setUp(self) -> None:
        self.area = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.area, True)
        self.directory = self.area / "packages"
        self.source = self.area / "source"
        self.source.mkdir()

    def test_a_forge_installs_from_a_directory_and_is_removed(self) -> None:
        said = install([str(forge(self.source))], self.directory)
        self.assertEqual(said, [f"harbour installed from {self.source / 'harbour'}"])
        self.assertTrue((self.directory / "harbour/forge.json").is_file())
        self.assertEqual(remove(["harbour"], self.directory), ["harbour removed"])
        with self.assertRaises(GenerationError):
            remove(["harbour"], self.directory)

    def test_a_forge_claiming_an_installed_forges_host_is_refused_naming_both(self) -> None:
        install([str(forge(self.source, "harbour", hosts=["github.com"]))], self.directory)
        with self.assertRaises(GenerationError) as caught:
            install([str(forge(self.source, "quay", hosts=["github.com"]))], self.directory)
        self.assertIn("forge quay: claims github.com, which forge harbour also claims", str(caught.exception))
        self.assertFalse((self.directory / "quay").exists())

    def test_reinstalling_a_forge_replaces_it_rather_than_contesting_its_own_hosts(self) -> None:
        install([str(forge(self.source))], self.directory)
        self.assertEqual(install([str(self.source / "harbour")], self.directory)[0][:17], "harbour installed")

    def test_a_forge_whose_module_is_broken_is_not_installed(self) -> None:
        with self.assertRaises(GenerationError):
            install([str(forge(self.source, module="raise RuntimeError('no')\n"))], self.directory)
        self.assertFalse((self.directory / "harbour").exists())


class VerbTest(unittest.TestCase):
    def test_list_prints_each_installed_forge_with_its_hosts_and_credential(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            area = Path(scratch)
            forge(area)
            with mock.patch.object(cli_forge, "directory", return_value=area), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                cli_forge.forge_main(["list"])
        printed = out.getvalue()
        self.assertIn("harbour  harbour — a forge", printed)
        self.assertIn("claims: harbour.example", printed)
        self.assertIn("credential: a token in HARBOUR_TOKEN", printed)

    def test_list_with_none_installed_says_nothing_changes(self) -> None:
        with tempfile.TemporaryDirectory() as scratch, \
                mock.patch.object(cli_forge, "directory", return_value=Path(scratch)), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            cli_forge.forge_main(["list"])
        self.assertIn("none installed", out.getvalue())

    def test_check_accepts_the_toy_forge(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            cli_forge.forge_main(["check", str(checkout_packages.PACKAGES / "toy-forge")])
        self.assertIn("FORGE        answers the protocol, and is accepted", out.getvalue())


class CatalogTest(unittest.TestCase):
    def test_the_toy_forge_is_on_the_catalogs_forges_list_and_nothing_else_moved(self) -> None:
        """A forge is a list beside the catalog: the languages and targets read as they did."""
        self.assertIn("toy-forge", [one.name for one in FORGES])
        self.assertNotIn("toy-forge", [one.name for one in PACKAGES])
        self.assertNotIn("toy-forge", [one.name for one in TARGETS])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
