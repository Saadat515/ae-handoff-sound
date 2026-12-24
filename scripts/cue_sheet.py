#!/usr/bin/env python3
"""Print a sound cue sheet from a project manifest.

Usage: cue_sheet.py <manifest.json>
Lists every cue with frame, timecode, type and sync point, grouped
by stem, so sound design can be built by hand against the picture.
"""
import json
import sys
from collections import defaultdict


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    manifest = json.load(open(sys.argv[1]))
    fps = manifest["comp"]["fps"]
    cues = sorted(manifest.get("sound_cues", []), key=lambda c: c["frame"])

    print(f"Sound cue sheet: {manifest.get('project', 'edit')} at {fps} fps")
    print("frame  time     stem    cue                          sync")
    for cue in cues:
        frame = cue["frame"]
        seconds = frame / fps
        print(f"{frame:5d}  {seconds:6.2f}s  {cue['type']:<7} "
              f"{cue['label']:<28} {cue.get('sync', '')}")

    stems = defaultdict(int)
    for cue in cues:
        stems[cue["type"]] += 1
    print("stems to build:", ", ".join(f"{k} x{v}" for k, v in sorted(stems.items())))
    print("mix target: about -14 LUFS integrated, true peak at or below -1 dB, "
          "voice intelligible on a phone speaker")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
