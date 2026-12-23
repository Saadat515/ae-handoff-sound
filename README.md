# AE Project Handoff and Sound Design

A Claude skill with one rule: no edit is finished when only a flattened video exists.

Every AI-made edit ships with a project manifest, a generated ExtendScript builder that recreates the editable After Effects project when run once, its assets, and a sound cue sheet. Small changes never require regenerating the whole video, and sound design stays in the editor's hands instead of trusting flattened AI audio.

## How it works
1. The model writes `manifest.json`: composition, shots, layers, live text, markers, sound cues.
2. `scripts/manifest_to_ae.py` turns the manifest into `build-project.jsx`.
3. Run the .jsx once inside After Effects and save the project as .aep.
4. `scripts/cue_sheet.py` prints the sound cue sheet for hand-built stems: voice, music, effects, ambience.

## What is inside
- `SKILL.md` — the handoff rule, project building, hand sound design, checklist.
- `references/ae-project-structure.md` — folders, compositions, layer rules, builder limits stated honestly.
- `references/sound-design.md` — why AI audio fails, the stem method, sync rules, mix targets.
- `assets/manifest-template.json` — a working manifest example.
- `scripts/manifest_to_ae.py` and `scripts/cue_sheet.py` — tested generators.

## Install
```bash
npx skills add Saadat515/ae-handoff-sound -g -a claude-code
```

## License
MIT
