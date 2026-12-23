PATCH

**An event model is told as a story: a screen a person acts on is drawn with the view it shows, as it stands
then.** A view used to be drawn once, after every event it would ever read, so a model put every action first
and every view at the end, and the feed screen appeared six times before anything said what was on it. A
state-change slice may now open with the read model its screen shows (`rmo → ui → cmd → evt+`), naming in
`shows` the events that changed it since it was last shown. The view is still defined and built once, by its
own state-view slice; `check-model` holds a shown view to that definition and to what has happened by then.
The modelling stage is told to write in story order, and to model a person arriving (a sign-in the front door
reports) as a translation, not a screen.

On an event-sourced service, a slice that issues a command now names in `folds`, from `planned`, what that
command reads back from its own stream before it decides (`folds: []` where it decides from its input alone),
so the builder loads the state the model says and a reader sees why no read model is needed.

**Catch-up:** `slipwai migrate` brings the new model checks and modelling instructions. Give every `planned`
or `implemented` slice that issues a command on an event-sourced service its `folds` — the events its Decider
already rehydrates from, read off its code, or `[]` — until `make check-model` passes. A model otherwise
still passes; redraw it on the board to tell it as a story.
