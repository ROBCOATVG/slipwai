"""A push the forge refused for no reason git names is made once more before the merge is refused.

poop-acheivment-chart's QST18 passed its gate, was told *failed to push some refs*, and waited two days for a
person to say *ask again*: nothing was wrong with the slice, and the next push would have landed.
"""
from __future__ import annotations

import unittest
from pathlib import Path

import checkout_packages  # noqa: F401
from harbourmaster_fixture import MergeFixture


class PushAgainTest(MergeFixture):
    def setUp(self) -> None:
        super().setUp()
        self.forge = self.root.parent / f"{self.root.name}.git"
        self.git("init", "--quiet", "--bare", "--initial-branch=main", str(self.forge))
        self.git("remote", "add", "origin", str(self.forge))
        self.git("push", "--quiet", "origin", "main")
        self.git("fetch", "--quiet", "origin")

    def refuse_pushes(self, times: str) -> None:
        """The forge turns away a push to trunk: `once`, or `always`."""
        hook = Path(self.forge) / "hooks/pre-receive"
        hook.parent.mkdir(parents=True, exist_ok=True)
        once = 'if [ -f "$GIT_DIR/refused-once" ]; then exit 0; fi\n: > "$GIT_DIR/refused-once"\n'
        # Trunk alone: the merge ref and the logs travel through the same forge, and are let through.
        hook.write_text("#!/bin/sh\nwhile read old new ref; do\nif [ \"$ref\" = refs/heads/main ]; then\n"
                        + (once if times == "once" else "")
                        + "echo 'the forge is having a moment' >&2\nexit 1\nfi\ndone\nexit 0\n", encoding="utf-8")
        hook.chmod(0o755)

    def test_a_push_refused_once_lands_on_the_second(self) -> None:
        self.slice_branch("ORD-01", "order.txt", "an order\n")
        self.ask("ORD-01")
        self.refuse_pushes("once")
        done = self.run_once()
        answer = self.answer()
        self.assertEqual(answer.kind, "granted", done.stdout + done.stderr + str(answer.fields))
        self.assertEqual(self.git("rev-parse", "main", where=self.forge).stdout.strip(), answer.fields["commit"])

    def test_a_push_refused_twice_is_refused_with_what_the_forge_said(self) -> None:
        self.slice_branch("ORD-01", "order.txt", "an order\n")
        self.ask("ORD-01")
        self.refuse_pushes("always")
        self.run_once()
        answer = self.answer()
        self.assertEqual(answer.kind, "refused")
        self.assertIn("the forge is having a moment", str(answer.fields["why"]))
        self.assertIn("pushed twice", str(answer.fields["why"]))


if __name__ == "__main__":
    unittest.main()
