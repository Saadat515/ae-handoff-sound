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
- Every element on its own layer, named by role: `TXT_hook`, `IMG_rose`, `VID_build`, `SFX_whoosh_01`, `MUS_bed`, `SHP_pill`.
- Text is live text with font, size, tracking and color in the manifest.
- Animation is keyframes with named easing or expressions, so timing can be nudged frame by frame.
- AI footage is replaceable: same layer, new source, timing untouched.
- Null objects drive grouped movement so one change moves the group.

## Manifest schema

Validate before generating: `scripts/manifest_validate.py <manifest.json> [--assets-dir <dir>]`.
It checks required fields, frame ranges, duplicate names, unknown layer
types and effect match names, and the field shapes below.

### Composition
`comp`: `width`, `height`, `fps`, `duration_frames`, plus `motion_blur`
(default true), `shutter_angle` (default 180), `motion_blur_samples`
(default 16). The builder enables comp motion blur and sets shutter/samples.
The base comp is the delivery size — Reels 1080x1920, 4:5 1080x1350,
square 1080x1080, landscape 1920x1080 — never 2K/4K because the footage
is large. The validator rejects a comp over 1920 on the long edge unless
`comp.allow_large: true` (only when the editor explicitly asked). Footage
and image layers fit the comp by default (`fit: cover`, or `contain`);
an explicit `scale` overrides the fit.

### Layers
Common fields: `name`, `type` (`text`, `footage`, `image`, `audio`,
`solid`, `shape`, `null`, `adjustment`), `in_frame`, `out_frame`,
`position` [x, y], `scale` (number or [x, y]), `rotation`, `opacity`,
`anchor_point`, `parent` (layer name), `motion_blur` (default: true for
moving layers — layers with keyframes, typing or a transition — false
otherwise; set it explicitly to override).

- Text: `text`, `font`, `size`, `color` (hex), `tracking`, `leading`,
  `align: left|center|right` (default center). The builder creates a
  live text layer, sets paragraph justification from `align`, and anchors
  the layer by its real text bounds (`sourceRectAtTime`) so `position`
  means the aligned point — for center align, the center of the text —
  not the baseline origin After Effects defaults to. Without this, text
  that looked centered in the rendered video lands scattered in the
  project. Position keyframes use the same aligned point.
- Footage/image/audio: `asset` relative path. Missing assets become a
  magenta `MISSING_<name>` placeholder and are reported by the self-check.
- Source trim: footage/audio layers accept `source_in_frame` (in comp
  frames, default 0): the source frame shown at the layer's `in_frame`.
  The builder shifts `layer.startTime` back by `source_in_frame / fps`
  while `inPoint`/`outPoint` stay on the timeline, so a clip cut from
  the middle of a file does not silently restart at frame 0. Set it
  whenever the edit uses part of a longer source file.
- Audio control: `mute: true` (or `audio_enabled: false`) sets
  `layer.audioEnabled = false`; `audio_levels_db` sets Audio Levels.
  AI footage audio is muted by default in templates; sound is rebuilt
  from stems (see sound-design.md).
- Shape: `shape: {kind: rounded_rect|rect|ellipse, size: [w, h],
  radius, fill: "#hex", fill_opacity, stroke: "#hex", stroke_width}`.
  The builder creates a real shape layer with a vector group, primitive,
  fill and stroke.
- Masks: `masks: [{name, mode: add|subtract|intersect|difference|none,
  inverted, path: [[x, y], ...] or rect: [x, y, w, h], feather: [x, y],
  opacity, expansion}]`.
- Effects: `effects: [{match_name, name, params}]` added by AE match
  name (for example `ADBE Gaussian Blur 2`, `ADBE Drop Shadow`,
  `ADBE Glo2`, `ADBE Tint`, `ADBE Linear Wipe`). Param values are
  scalars/arrays, or `{keyframes: [[frame, value], ...]}`. Unknown match
  names fail validation unless the manifest sets
  `allow_custom_effects: true` (third-party plugins).
- Text animators: `text_animators: [{name, properties: {opacity,
  position, scale, rotation, tracking, fill_color}, selector:
  {based_on: characters|words|lines, start, end, offset, smoothness,
  offset_keyframes: [[frame, value], ...]}}]` — a range selector with
  animator properties, built on the live text layer.
- Typewriter: `typing: {duration_frames}` or `{chars_per_second}`,
  optional `cursor: "|"`. Built as an editable Source Text expression
  revealing characters over time, so the editor can retime it by editing
  the expression values.

### Keyframes and easing
`keyframes` maps a transform property (`position`, `scale`, `rotation`,
`opacity`, `anchor_point`) to a list of entries. The builder calls
`setValueAtTime` for every entry and `setTemporalEaseAtKey` with real
`KeyframeEase(speed, influence)` values for incoming and outgoing sides.

Entry forms:
- `[frame, value]` — layer default influence (`easing_influence`, default 50), speed 0.
- `[frame, value, {influence_in, speed_in, influence_out, speed_out}]`
- `{frame, value, ease_in: {influence, speed}, ease_out: {influence, speed}}`

Layer preset `easing: "soft-entrance-15-85"` (the editor's entrance):
first keyframe outgoing influence 15%, speed 0; last keyframe incoming
influence 85%, speed 0 — equivalent to cubic-bezier(0.15, 0, 0.15, 1).
Explicit per-keyframe ease values override the preset.

Example (text entrance + shape scale) is in
`assets/manifest-template.json`: `TXT_hook` animates position, opacity
and rotation; `SHP_pill` animates scale and opacity.

### Transitions
`transition_in` on a shot (applies to its visual layers) or on one layer:
`{type: cross_dissolve, duration_frames}` keyframes opacity in;
`{type: wipe, duration_frames, angle}` adds a Linear Wipe effect with
Transition Completion keyframed 100 to 0.

## What the builder script does
- Creates the master composition with motion blur enabled.
- Imports assets (placeholder + report when missing), places layers at
  manifest positions and times, sets per-layer motion blur and audio mute.
- Creates live text layers, shape layers, solids, nulls and adjustment
  layers; adds masks, effects, text animators, typewriter expressions,
  transitions, markers and keyframes with easing influence/speed.
- Self-checks at the end: counts built layers against the manifest and
  alerts inside AE listing every layer, asset, font, effect or animator
  that failed, instead of failing silently.

## Limits, stated honestly
- Validation and the JSX self-check catch manifest and build errors, but
  there is no automated test inside After Effects here: the editor still
  runs the builder once in AE and confirms the result. Say so in the
  handoff notes.
- Complex effects, third-party plugins and hand-tuned graph editor curves
  may need manual finishing.
- The builder recreates structure and timing, not taste. Final polish
  stays with the editor, which is the point.
