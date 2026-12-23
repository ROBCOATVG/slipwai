"""A folder on a hosted board: uploaded, cloned or picked by name, and never a path somebody types.

Each test writes a policy naming a projects folder and points `machine_policy.where` at it; with no policy
every one of these controls is the machine's own dialog, which `test_folder_field.py` already holds.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import checkout_packages  # noqa: F401

from slipwai import design_docs, folder_field, hosted_folders, machine_policy


def piece(upload: str, path: str, data: bytes, offset: int = 0, **more: object) -> dict:
    return {"id": upload, "path": path, "data": base64.b64encode(data).decode("ascii"), "offset": offset, **more}


class HostedTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp()).resolve() / "projects"
        policy = self.home.parent / "policy.json"
        policy.write_text(json.dumps({"projects": str(self.home)}), encoding="utf-8")
        patched = mock.patch.object(machine_policy, "where", lambda: policy)
        patched.start()
        self.addCleanup(patched.stop)

    def test_no_policy_names_no_projects_folder_and_the_field_is_the_machines_own(self) -> None:
        with mock.patch.object(machine_policy, "where", lambda: self.home / "none.json"):
            self.assertIsNone(machine_policy.projects())
            self.assertNotIn("data-upload", folder_field.folder_field("brief", ""))
            with self.assertRaisesRegex(ValueError, "names no projects folder"):
                hosted_folders.take(piece("abcdefgh", "prd.md", b"x"))

    def test_a_folder_arrives_a_piece_at_a_time_with_every_file_in_its_place(self) -> None:
        landed = hosted_folders.take(piece("abcdefgh", "prd.md", b"# PRD\n"))
        hosted_folders.take(piece("abcdefgh", "look/logo.png", b"\x89PNG"))
        hosted_folders.take(piece("abcdefgh", "look/logo.png", b"-more", offset=4))
        folder = self.home / ".uploads/abcdefgh"
        self.assertEqual(landed, str(folder))
        self.assertEqual((folder / "prd.md").read_text(encoding="utf-8"), "# PRD\n")
        self.assertEqual((folder / "look/logo.png").read_bytes(), b"\x89PNG-more")
        hosted_folders.take(piece("abcdefgh", "look/logo.png", b"new"))  # a first piece starts the file again
        self.assertEqual((folder / "look/logo.png").read_bytes(), b"new")
        self.assertEqual(hosted_folders.uploaded(landed), "2 files")

    def test_one_file_answers_the_file_itself(self) -> None:
        landed = hosted_folders.take(piece("abcdefgh", "requirements.md", b"# It\n", file=True))
        self.assertEqual(landed, str(self.home / ".uploads/abcdefgh/requirements.md"))
        self.assertEqual(hosted_folders.uploaded(landed), "requirements.md")
        self.assertEqual(hosted_folders.uploaded(str(self.home.parent / "elsewhere")), "")

    def test_nothing_is_written_outside_the_upload_and_a_dotfile_does_not_travel(self) -> None:
        for path in ("../escape.md", "/etc/passwd", "a/../../b", "", "C:/Windows/x"):
            with self.assertRaisesRegex(ValueError, "not a place inside"):
                hosted_folders.take(piece("abcdefgh", path, b"x"))
        hosted_folders.take(piece("abcdefgh", ".env", b"SECRET=1"))
        hosted_folders.take(piece("abcdefgh", ".git/config", b"x"))
        self.assertEqual([one for one in (self.home / ".uploads/abcdefgh").rglob("*")], [])
        for name in ("short", "../../abcdefgh", "abc def gh"):
            with self.assertRaisesRegex(ValueError, "8 to 40 letters and digits"):
                hosted_folders.take(piece(name, "prd.md", b"x"))
        with self.assertRaisesRegex(ValueError, "base64"):
            hosted_folders.take({"id": "abcdefgh", "path": "prd.md", "data": "not base64!"})
        self.assertFalse((self.home.parent / "escape.md").exists())

    def test_an_upload_is_held_to_what_a_brief_carries(self) -> None:
        with mock.patch.object(hosted_folders, "FILES", 2), mock.patch.object(hosted_folders, "BYTES", 10):
            hosted_folders.take(piece("abcdefgh", "a.md", b"12345"))
            hosted_folders.take(piece("abcdefgh", "b.md", b"123"))
            with self.assertRaisesRegex(ValueError, "more than 2 files"):
                hosted_folders.take(piece("abcdefgh", "c.md", b"1"))
            with self.assertRaisesRegex(ValueError, "MB, which is more than a brief"):
                hosted_folders.take(piece("abcdefgh", "b.md", b"123", offset=3))
        self.assertEqual((hosted_folders.FILES, hosted_folders.BYTES), (design_docs.FILES, design_docs.BYTES))

    def test_an_upload_nobody_touched_for_a_day_is_cleared_when_the_next_begins(self) -> None:
        hosted_folders.take(piece("oldoldold", "prd.md", b"x"))
        old = self.home / ".uploads/oldoldold"
        stale = time.time() - hosted_folders.KEPT - 60
        os.utime(old, (stale, stale))
        hosted_folders.take(piece("newnewnew", "prd.md", b"x"))
        self.assertFalse(old.exists())
        self.assertTrue((self.home / ".uploads/newnewnew/prd.md").is_file())

    def test_projects_are_listed_by_name_and_an_upload_is_not_one(self) -> None:
        for name in ("recap", "hr-tracker", ".uploads"):
            (self.home / name).mkdir(parents=True)
        (self.home / "notes.txt").write_text("", encoding="utf-8")
        self.assertEqual(hosted_folders.listed(),
                         [("hr-tracker", str(self.home / "hr-tracker")), ("recap", str(self.home / "recap"))])

    def test_a_slice_worktree_beside_its_project_is_not_a_project(self) -> None:
        project = self.home / "colleague-feed"
        project.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        subprocess.run(["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-q", "--allow-empty", "-m", "first"], check=True)
        for slice_id in ("S1", "S11"):
            subprocess.run(["git", "-C", str(project), "worktree", "add", "-q", "-b", f"slice/{slice_id}",
                            str(self.home / f"colleague-feed-{slice_id}")], check=True)
        (self.home / "being-made").mkdir()  # no .git yet: still somebody's project
        self.assertEqual(hosted_folders.listed(),
                         [("being-made", str(self.home / "being-made")), ("colleague-feed", str(project))])

    def test_a_repository_is_cloned_under_its_own_name_once(self) -> None:
        for address in ("", "recap", "/tmp/recap", "file:///tmp/recap", "--upload-pack=x", "http://host/a/b",
                        "https://host/a/b; rm -rf ~"):
            with self.assertRaisesRegex(ValueError, "named by its address"):
                hosted_folders.clone(address)
        ran: list[list[str]] = []

        def git(argv: list[str], **_: object) -> subprocess.CompletedProcess:
            ran.append(argv)
            if argv[1] == "clone":
                Path(argv[-1]).mkdir(parents=True)
                return subprocess.CompletedProcess(argv, 0, "", "")
            return subprocess.CompletedProcess(argv, 0, "https://github.com/acme/recap\n", "")

        with mock.patch.object(hosted_folders.subprocess, "run", git):
            landed = hosted_folders.clone("https://github.com/acme/recap.git")
            self.assertEqual(landed, str(self.home / "recap"))
            self.assertEqual(ran[-1][:3], ["git", "clone", "--quiet"])
            self.assertEqual(hosted_folders.clone("https://github.com/acme/recap"), landed)  # already here
            self.assertEqual(len([one for one in ran if one[1] == "clone"]), 1)
            with self.assertRaisesRegex(ValueError, "already a project called recap"):
                hosted_folders.clone("git@github.com:other/recap.git")

    def test_a_clone_git_refuses_says_what_git_said_and_leaves_nothing(self) -> None:
        def git(argv: list[str], **_: object) -> subprocess.CompletedProcess:
            Path(argv[-1]).mkdir(parents=True)
            return subprocess.CompletedProcess(argv, 128, "", "fatal: repository not found\n")

        with mock.patch.object(hosted_folders.subprocess, "run", git), \
                self.assertRaisesRegex(ValueError, "could not be cloned: fatal: repository not found"):
            hosted_folders.clone("https://github.com/acme/gone")
        self.assertFalse((self.home / "gone").exists())

    def test_each_field_is_what_it_is_for_somebody_at_a_browser(self) -> None:
        (self.home / "recap").mkdir(parents=True)
        brief = folder_field.folder_field("brief", "")
        self.assertIn('data-upload="brief" hidden webkitdirectory', brief)
        self.assertIn("Choose a folder from your computer", brief)
        self.assertIn('data-upload="prd" hidden data-file', folder_field.folder_field("prd", "", file=True))
        landed = hosted_folders.take(piece("abcdefgh", "prd.md", b"x"))
        again = folder_field.folder_field("brief", landed)
        self.assertIn("Choose another folder", again)
        self.assertIn("Uploaded: 1 file<", again)
        output = folder_field.folder_field("output", "/somewhere/typed")
        self.assertIn(f'type="hidden" id="output" name="output" value="{self.home}"', output)
        self.assertNotIn("/somewhere/typed", output)
        attach = folder_field.folder_field("attach", str(self.home / "recap"))
        self.assertIn(f'<option value="{self.home / "recap"}" selected>recap</option>', attach)
        root = folder_field.folder_field("root", "/somewhere/typed", required=True)
        self.assertIn('data-clone="root"', root)
        self.assertIn('type="hidden" id="root" name="root" value=""', root)  # a path nobody fetched is not kept
        self.assertIn("Fetched: recap", folder_field.folder_field("root", str(self.home / "recap")))


if __name__ == "__main__":
    unittest.main()
