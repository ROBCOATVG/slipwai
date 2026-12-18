PATCH

**A storyboard's screens are styled on a hosted board, as they are on your own.** The storyboard framed
each screen in a bare `sandbox`, which takes the frame's origin away. The screen's stylesheet was then
requested as if from another site, and the browser sent no cookie with it. Behind a hosted board's sign-in
the stylesheet was refused, and the screens showed as unstyled text, put up for your verdict. On a board
with no sign-in they rendered, so the stage never saw it. The storyboard skill now frames a static screen with
`sandbox="allow-same-origin"`, which still withholds scripts, forms, popups, navigation and downloads, and
`existing.py --check`, which the drawing runs and the stage runs when it ends, refuses a frame without it.

**Catch-up:** `slipwai migrate` carries the new `skills/storyboard/SKILL.md` and
`scripts/agents/existing.py`. A storyboard already drawn keeps its frames: disapprove it with "frames need
`sandbox="allow-same-origin"`" and the redraw follows the skill.
