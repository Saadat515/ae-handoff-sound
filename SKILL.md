---
name: ae-handoff-sound
description: Deliver every AI-made edit with an editable After Effects project builder and a sound cue sheet, so the editor can make small changes without regenerating the video and can do the sound design by hand instead of trusting AI audio. Use whenever an edit, reel or motion piece is finished and handed over.
---

# AE Project Handoff and Sound Design

## The rule

- No edit is finished when only a flattened video exists. Every AI-made edit ships with an editable After Effects project builder, its assets, and a sound cue sheet, so small changes never require regenerating the whole video.

- A model usually cannot write a binary .aep directly. The honest equivalent is a project manifest plus a generated ExtendScript .jsx that rebuilds the project inside After Effects when run once. Say this plainly instead of pretending a video file is editable.

## Build the editable project

- Scripts live beside this file in `scripts/` and resolve relative to the skill folder; run them from there (or by their full path). Asset paths in the manifest resolve relative to the generated .jsx file, so keep the .jsx beside the assets folder.

- Read [the AE project structure](references/ae-project-structure.md) before planning any edit that will be handed over.

- The base composition is always the delivery size, never the footage size. For Instagram Reels that is 1080x1920 (9:16 HD); 4:5 is 1080x1350, square 1080x1080, landscape 1920x1080. Never build the comp at 2K or 4K just because the source footage is large — 4K footage gets scaled down to fit the HD comp (footage layers fit-cover by default), which keeps text sizes, positions and render times predictable. A larger comp only when the editor explicitly asks, recorded as `comp.allow_large: true`.

- Write a manifest first using [the manifest template](assets/manifest-template.json): composition size, frame rate, duration, shots with in and out frames, layers with type, text, position, scale, easing and asset paths, markers for beats and cues. The schema covers live text (font/size/color), shape layers (rounded rect, fill, radius), masks, effects by match name with parameters, text animators with range selectors, typewriter reveal, per-layer audio mute, cross-dissolve/wipe transitions, motion blur (comp on by default; per layer default on for moving layers), and keyframes on position/scale/opacity/rotation with incoming/outgoing easing influence and speed — including the editor's soft entrance preset `soft-entrance-15-85` (outgoing 15% speed 0, incoming 85% speed 0).

- Validate the manifest before generating: `python3 scripts/manifest_validate.py <manifest.json>`. It catches bad frame ranges, unknown layer types/effects and malformed fields. The generated .jsx also self-checks inside AE and alerts listing any layer or asset that failed to build. There is no automated in-AE test here: the editor still runs the builder once in After Effects and confirms — state that in the handoff notes.

- Generate the builder with `python3 scripts/manifest_to_ae.py <manifest.json> <output.jsx>` and deliver the .jsx beside the assets folder.

- Keep every element on its own named layer. Text stays live text, never baked into an image. Animation stays keyframes and expressions, never pre-rendered, unless the effect truly cannot be rebuilt.

- Separate what AI generated from what is hand-built. AI footage sits on its own layers so it can be swapped, trimmed or replaced without touching typography, timing or sound markers.

- Version the handoff. Name files with date and version, and note what changed, so a fix never overwrites the last good project.

- Persian/Arabic text: set `direction: "rtl"` on the text layer (auto-detected from the text if omitted); the builder sets right-to-left paragraph direction and defaults the font to Vazirmatn. Declare `font_file` when shipping a font so the validator checks it exists; a missing font shifts anchor and size.

- Long text wraps automatically to the comp width (breaks at spaces only, never at ZWNJ, so Persian compounds stay joined; set `wrap: false` or `max_width` on the layer to override). The width estimate is approximate, not real font metrics, so check the first in-AE build visually. The anchor is taken from the real multi-line bounds.

- Font preflight: the generated builder checks every font the manifest needs (installed fonts where AE exposes them, plus `font_file` paths beside the .jsx) and stops before creating the comp if any is missing, listing them all at once, instead of laying text out with a substitute font.

## Sound design by hand

- Read [sound design workflow](references/sound-design.md) before planning audio for any edit.

- Treat AI-generated audio as a placeholder only. Mute it, keep it on a reference track if useful, and rebuild sound in stems the editor controls: voice, music, effects, ambience.

- Deliver a cue sheet, not finished audio. Generate one with `python3 scripts/cue_sheet.py <manifest.json>` listing every cue with frame, time, type and sync point.

- Sync sound to the same beat map as the picture. Whoosh on the move, click on the lock, thud on the landing, silence one beat before the reveal.

- Mix to delivery loudness and state it: around -14 LUFS integrated for social platforms, true peak at or below -1 dB, voice always intelligible over music through ducking.

## Handoff checklist

- Flattened preview video for quick viewing.
- Manifest JSON (validated), generated .jsx builder, assets folder with footage, stills and fonts named.
- Sound cue sheet with stems plan and loudness target.
- One paragraph of notes: what is AI generated, what is hand-built, what to check first, and how to rebuild after a change.
