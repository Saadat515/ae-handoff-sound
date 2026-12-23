# AE project structure for editable handoff

## Folder structure
- `01_footage` AI clips and camera footage, original files, never recompressed copies.
- `02_stills` generated stills and reference frames.
- `03_audio` voice, music, effects and ambience stems in separate subfolders.
- `04_fonts` font files or a note naming the exact fonts and weights.
- `05_project` manifest, builder .jsx and notes.

## Composition structure
- One master composition at delivery size, frame rate and duration.
- One precomposition per shot when a shot has its own internal animation, so a shot can be retimed without breaking the master.
- Adjustment layers for grain, color and vignette on top, never baked into footage.
- Markers on the master for beats, downbeats, reveals and sound cues.

## Layer rules
- Every element on its own layer, named by role: `TXT_hook`, `IMG_rose`, `VID_build`, `SFX_whoosh_01`, `MUS_bed`.
- Text is live text with font, size, tracking and color in the manifest.
- Animation is keyframes with named easing or expressions, so timing can be nudged frame by frame.
- AI footage is replaceable: same layer, new source, timing untouched.
- Null objects drive grouped movement so one change moves the group.

## What the builder script does
- Creates the master composition and shot precompositions.
- Imports assets, places layers at manifest positions and times.
- Creates live text layers, solid and shape layers, markers and basic keyframes with easing.
- The editor then opens the project, checks fonts and asset paths, and adjusts by hand.

## Limits, stated honestly
- Complex effects, third-party plugins and hand-tuned graph editor curves may need manual finishing.
- The builder recreates structure and timing, not taste. Final polish stays with the editor, which is the point.
