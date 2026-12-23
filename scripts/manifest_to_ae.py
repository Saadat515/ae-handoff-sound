#!/usr/bin/env python3
"""Generate an After Effects ExtendScript builder from a manifest.

Usage: manifest_to_ae.py <manifest.json> <output.jsx>
Run the .jsx once inside After Effects (File > Scripts > Run Script File)
to rebuild the editable project: master comp, shot layers, live text,
markers and basic keyframes. Assets are imported by relative path when
found beside the script.
"""
import json
import sys


def js_str(value) -> str:
    return json.dumps(str(value))


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    manifest = json.load(open(sys.argv[1]))
    comp = manifest["comp"]
    fps = comp["fps"]
    lines = [
        "// Generated AE project builder. Run once inside After Effects.",
        "app.beginUndoGroup('Build editable project');",
        "var proj = app.project;",
        f"var comp = proj.items.addComp({js_str(manifest.get('project', 'edit'))}, "
        f"{comp['width']}, {comp['height']}, 1, {comp['duration_frames'] / fps}, {fps});",
    ]
    for marker in manifest.get("markers", []):
        lines.append(
            f"comp.markerProperty.setValueAtTime({marker['frame'] / fps}, "
            f"new MarkerValue({js_str(marker['label'])}));")
    for shot in manifest.get("shots", []):
        lines.append(f"// {shot['name']}")
        for layer in shot.get("layers", []):
            start = layer.get("in_frame", shot.get("in_frame", 0)) / fps
            end = layer.get("out_frame", shot.get("out_frame", comp["duration_frames"])) / fps
            if layer["type"] == "text":
                lines.append(
                    f"var layer = comp.layers.addText({js_str(layer['text'])});")
                lines.append(f"layer.name = {js_str(layer['name'])};")
                lines.append(
                    "var doc = layer.property('Source Text').value; "
                    f"doc.fontSize = {layer.get('size', 48)}; "
                    f"layer.property('Source Text').setValue(doc);")
            elif layer["type"] in ("footage", "image", "audio"):
                lines.append(
                    "var io = new ImportOptions(new File("
                    f"Folder.current.absoluteURI + '/' + {js_str(layer['asset'])}));"
                    " var item = proj.importFile(io); var layer = comp.layers.add(item);")
                lines.append(f"layer.name = {js_str(layer['name'])};")
            else:
                lines.append(
                    f"var layer = comp.layers.addSolid([0,0,0], {js_str(layer['name'])}, "
                    f"{comp['width']}, {comp['height']}, 1);")
            lines.append(f"layer.startTime = {start}; layer.outPoint = {end};")
            pos = layer.get("position")
            if pos:
                lines.append(
                    f"layer.property('Position').setValue([{pos[0]}, {pos[1]}]);")
            if layer.get("scale"):
                s = layer["scale"]
                lines.append(f"layer.property('Scale').setValue([{s}, {s}]);")
    lines += ["comp.openInViewer();", "app.endUndoGroup();"]
    open(sys.argv[2], "w").write("\n".join(lines) + "\n")
    print(f"wrote {sys.argv[2]} with {len(lines)} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
