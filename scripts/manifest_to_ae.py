#!/usr/bin/env python3
"""Generate an After Effects ExtendScript builder from a manifest.

Usage: manifest_to_ae.py <manifest.json> <output.jsx>
Validate first: manifest_validate.py <manifest.json>

Run the .jsx once inside After Effects (File > Scripts > Run Script File)
to rebuild the editable project: master comp with motion blur, shot layers
(text, footage, image, audio, solid, shape, null, adjustment), masks,
effects, text animators, typewriter reveal, per-layer audio mute,
transitions between shots, markers and keyframes. The generated script
self-checks every layer and alerts in AE listing anything that failed
to build or any missing asset (a placeholder solid is left in its place).
Assets are imported by relative path when found beside the script.
"""
import json
import sys


def js(value) -> str:
    return json.dumps(value)


def wrap_text(text, size, comp_width, max_width=None):
    """Wrap long text to fit the comp width (approximate glyph widths).

    Breaks only at spaces: ZWNJ (U+200C) is never a break point, so Persian
    compound words stay joined. Existing newlines are respected. Width is
    estimated (~0.5em average glyph), not real font metrics, so the first
    in-AE build still needs a visual check.
    """
    limit = max_width or comp_width * 0.86
    out_lines = []
    for para in str(text).split("\n"):
        words = para.split(" ")
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            width = sum(0.30 if c == " " else 0.50 for c in trial) * size
            if line and width > limit:
                out_lines.append(line)
                line = word
            else:
                line = trial
        out_lines.append(line)
    return "\n".join(out_lines)


def hex_rgb(value):
    value = str(value).lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    return [round(int(value[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


HELPERS = r"""
var __errors = [];
var __base = (new File($.fileName)).parent; // assets resolve beside this JSX, not the AE working folder
var __built = 0;
function __setProp(obj, names, value) {
  for (var i = 0; i < names.length; i++) {
    try { var p = obj.property(names[i]); if (p) { p.setValue(value); return true; } } catch (e) {}
  }
  return false;
}
function __keyframe(prop, time, value, inInfluence, inSpeed, outInfluence, outSpeed) {
  prop.setValueAtTime(time, value);
  try {
    var idx = prop.nearestKeyIndex(time);
    var easeIn = new KeyframeEase(inSpeed || 0, inInfluence == null ? 50 : inInfluence);
    var easeOut = new KeyframeEase(outSpeed || 0, outInfluence == null ? 50 : outInfluence);
    prop.setTemporalEaseAtKey(idx, [easeIn], [easeOut]);
  } catch (e) {}
}
"""


def ease_args(layer, entry, is_first=False, is_last=False):
    """JS args: inInfluence, inSpeed, outInfluence, outSpeed for one keyframe.

    Entry forms: [frame, value], [frame, value, {ease_in/ease_out or
    influence_in/influence_out/speed_in/speed_out}], or
    {"frame": f, "value": v, "ease_in": {"influence": 85, "speed": 0},
     "ease_out": {"influence": 15, "speed": 0}}.
    Layer preset "soft-entrance-15-85": first key outgoing influence 15
    speed 0, last key incoming influence 85 speed 0.
    """
    opts = {}
    if isinstance(entry, dict):
        opts = entry
    elif isinstance(entry, list) and len(entry) > 2 and isinstance(entry[2], dict):
        opts = entry[2]
    default = layer.get("easing_influence", 50)
    ease_in = opts.get("ease_in") or {}
    ease_out = opts.get("ease_out") or {}
    in_inf = opts.get("influence_in", ease_in.get("influence", default))
    in_spd = opts.get("speed_in", ease_in.get("speed", 0))
    out_inf = opts.get("influence_out", ease_out.get("influence", default))
    out_spd = opts.get("speed_out", ease_out.get("speed", 0))
    if layer.get("easing") == "soft-entrance-15-85":
        if is_first and "influence_out" not in opts and not ease_out:
            out_inf, out_spd = 15, 0
        if is_last and "influence_in" not in opts and not ease_in:
            in_inf, in_spd = 85, 0
    return f"{in_inf}, {in_spd}, {out_inf}, {out_spd}"


def keyframe_entry(entry):
    if isinstance(entry, dict):
        return entry["frame"], entry["value"]
    return entry[0], entry[1]


def layer_js(layer, shot, comp, fps):
    """Return JSX lines building one layer inside try/catch."""
    name = layer.get("name", "layer")
    start_f = layer.get("in_frame", shot.get("in_frame", 0))
    end_f = layer.get("out_frame", shot.get("out_frame", comp["duration_frames"]))
    start, end = start_f / fps, end_f / fps
    L = [f"try {{ // {name}"]
    t = layer["type"]

    if t == "text":
        raw_text = layer.get('text', '')
        if layer.get('wrap', True):
            raw_text = wrap_text(raw_text, layer.get('size', 48), comp['width'],
                                 layer.get('max_width'))
        L.append(f"var layer = comp.layers.addText({js(raw_text)});")
        L.append("var doc = layer.property('Source Text').value;")
        L.append(f"doc.fontSize = {layer.get('size', 48)};")
        direction = layer.get("direction") or ("rtl" if any("\u0600" <= c <= "\u06ff" for c in layer.get("text", "")) else "ltr")
        font = layer.get("font") or ("Vazirmatn" if direction == "rtl" else None)
        if font:
            L.append(f"try {{ doc.font = {js(font)}; }} catch (e) {{ __errors.push({js(name + ': font not found: ' + str(font) + ' (anchor/size may shift until installed)')}); }}")
        if layer.get("color"):
            L.append(f"doc.fillColor = {js(hex_rgb(layer['color']))};")
        if layer.get("tracking") is not None:
            L.append(f"doc.tracking = {layer['tracking']};")
        if layer.get("leading") is not None:
            L.append(f"doc.leading = {layer['leading']};")
        align = layer.get("align", "center")
        justification = {"left": "LEFT_JUSTIFY", "center": "CENTER_JUSTIFY",
                         "right": "RIGHT_JUSTIFY"}.get(align, "CENTER_JUSTIFY")
        L.append(f"doc.justification = ParagraphJustification.{justification};")
        if direction == "rtl":
            L.append("try { doc.direction = ParagraphDirection.RIGHT_TO_LEFT; } catch (e) { __errors.push('RTL direction unsupported in this AE text engine'); }")
        L.append("layer.property('Source Text').setValue(doc);")
        # Anchor the text by its real bounds so position means the aligned
        # point (center by default), not the baseline origin AE defaults to.
        L.append("var __rect = layer.sourceRectAtTime(0, false);")
        if align == "left":
            L.append("layer.property('Anchor Point').setValue([__rect.left, __rect.top + __rect.height / 2]);")
        elif align == "right":
            L.append("layer.property('Anchor Point').setValue([__rect.left + __rect.width, __rect.top + __rect.height / 2]);")
        else:
            L.append("layer.property('Anchor Point').setValue([__rect.left + __rect.width / 2, __rect.top + __rect.height / 2]);")
    elif t in ("footage", "image", "audio"):
        asset = layer["asset"]
        L.append(f"var __file = new File(__base.absoluteURI + '/' + {js(asset)});")
        L.append("var layer;")
        L.append("if (__file.exists) {")
        L.append("  var item = proj.importFile(new ImportOptions(__file));")
        L.append("  layer = comp.layers.add(item);")
        L.append("} else {")
        L.append(f"  __errors.push({js(name + ': missing asset ' + asset)});")
        L.append(f"  layer = comp.layers.addSolid([1,0,1], {js('MISSING_' + name)}, {comp['width']}, {comp['height']}, 1);")
        L.append("}")
    elif t == "shape":
        shape = layer.get("shape", {})
        kind = shape.get("kind", "rounded_rect")
        size = shape.get("size", [400, 200])
        L.append("var layer = comp.layers.addShape();")
        L.append("var grp = layer.property('ADBE Root Vectors Group').addProperty('ADBE Vector Group');")
        L.append("var contents = grp.property('ADBE Vectors Group');")
        if kind == "ellipse":
            L.append("var prim = contents.addProperty('ADBE Vector Shape - Ellipse');")
            L.append(f"__setProp(prim, ['ADBE Vector Ellipse Size'], {js(size)});")
        else:
            L.append("var prim = contents.addProperty('ADBE Vector Shape - Rect');")
            L.append(f"__setProp(prim, ['ADBE Vector Rect Size'], {js(size)});")
            radius = shape.get("radius", 24 if kind == "rounded_rect" else 0)
            L.append(f"__setProp(prim, ['ADBE Vector Rect Roundness'], {radius});")
        if shape.get("fill"):
            L.append("var fill = contents.addProperty('ADBE Vector Graphic - Fill');")
            L.append(f"__setProp(fill, ['ADBE Vector Fill Color'], {js(hex_rgb(shape['fill']))});")
            if shape.get("fill_opacity") is not None:
                L.append(f"__setProp(fill, ['ADBE Vector Fill Opacity'], {shape['fill_opacity']});")
        if shape.get("stroke"):
            L.append("var stroke = contents.addProperty('ADBE Vector Graphic - Stroke');")
            L.append(f"__setProp(stroke, ['ADBE Vector Stroke Color'], {js(hex_rgb(shape['stroke']))});")
            L.append(f"__setProp(stroke, ['ADBE Vector Stroke Width'], {shape.get('stroke_width', 4)});")
    elif t == "null":
        L.append("var layer = comp.layers.addNull();")
    elif t == "adjustment":
        L.append(f"var layer = comp.layers.addSolid([0,0,0], {js(name)}, {comp['width']}, {comp['height']}, 1);")
        L.append("layer.adjustmentLayer = true;")
    else:  # solid
        color = hex_rgb(layer.get("color", "#000000"))
        L.append(f"var layer = comp.layers.addSolid({js(color)}, {js(name)}, {comp['width']}, {comp['height']}, 1);")

    L.append(f"layer.name = {js(name)};")
    # source_in_frame trims into the source file: shifting startTime back
    # by that offset makes the source frame shown at inPoint be
    # source_in_frame, not frame 0 of the file. Without this, footage
    # always starts at the beginning of the file (silent wrong trim).
    source_in = layer.get("source_in_frame", 0) or 0
    layer_start = start - source_in / fps
    note = f" // source_in_frame={source_in}" if source_in else ""
    L.append(f"layer.startTime = {layer_start}; layer.inPoint = {start}; layer.outPoint = {end};{note}")

    # Motion blur: explicit flag wins; default on for moving layers.
    moving = bool(layer.get("keyframes") or layer.get("animation")
                  or layer.get("typing") or shot.get("transition_in"))
    motion_blur = layer.get("motion_blur", moving)
    if t != "audio":
        L.append(f"try {{ layer.motionBlur = {str(bool(motion_blur)).lower()}; }} catch (e) {{}}")

    # Audio mute / levels (footage audio and audio layers).
    if layer.get("mute") or layer.get("audio_enabled") is False:
        L.append("try { layer.audioEnabled = false; } catch (e) {} // muted in manifest")
    elif layer.get("audio_levels_db") is not None:
        db = layer["audio_levels_db"]
        L.append(f"try {{ layer.property('Audio Levels').setValue([{db}, {db}]); }} catch (e) {{}}")

    if layer.get("position"):
        L.append(f"layer.property('Position').setValue({js(layer['position'])});")
    elif t in ("footage", "image"):
        L.append(f"layer.property('Position').setValue([{comp['width'] / 2}, {comp['height'] / 2}]);")
    # Footage fits the delivery comp (cover by default): 4K source scales
    # down into the 1080x1920 base instead of inflating the comp.
    fit = layer.get("fit", "cover" if t in ("footage", "image") else None)
    if fit in ("cover", "contain") and layer.get("scale") is None:
        fn = "Math.max" if fit == "cover" else "Math.min"
        L.append("try { var __s = %s(%s / layer.source.width, %s / layer.source.height) * 100; "
                 "layer.property('Scale').setValue([__s, __s]); } catch (e) {}"
                 % (fn, comp["width"], comp["height"]))
    if layer.get("scale") is not None:
        s = layer["scale"]
        L.append(f"layer.property('Scale').setValue({js(s if isinstance(s, list) else [s, s])});")
    if layer.get("rotation") is not None:
        L.append(f"layer.property('Rotation').setValue({layer['rotation']});")
    if layer.get("opacity") is not None:
        L.append(f"layer.property('Opacity').setValue({layer['opacity']});")
    if layer.get("anchor_point"):
        L.append(f"layer.property('Anchor Point').setValue({js(layer['anchor_point'])});")
    if layer.get("parent"):
        L.append(f"try {{ layer.parent = comp.layer({js(layer['parent'])}); }} catch (e) {{ __errors.push({js(name + ': parent not found')}); }}")

    # Generic keyframes: {"position": [[frame, [x, y]], ...], "opacity": [...]}
    prop_names = {"position": "Position", "scale": "Scale", "rotation": "Rotation",
                  "opacity": "Opacity", "anchor_point": "Anchor Point"}
    influence = layer.get("easing_influence", 50)
    for key, keys in (layer.get("keyframes") or {}).items():
        prop = prop_names.get(key, key)
        for i, entry in enumerate(keys):
            frame, value = keyframe_entry(entry)
            if key == "scale" and not isinstance(value, list):
                value = [value, value]
            args = ease_args(layer, entry, i == 0, i == len(keys) - 1)
            L.append(f"__keyframe(layer.property({js(prop)}), {frame / fps}, {js(value)}, {args});")

    # Masks.
    for mask in layer.get("masks") or []:
        mode = {"add": "MaskMode.ADD", "subtract": "MaskMode.SUBTRACT",
                "intersect": "MaskMode.INTERSECT", "difference": "MaskMode.DIFFERENCE",
                "none": "MaskMode.NONE"}.get(mask.get("mode", "add"), "MaskMode.ADD")
        if mask.get("rect"):
            x, y, w, h = mask["rect"]
            pts = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
        else:
            pts = mask.get("path", [])
        L.append("var mask = layer.property('ADBE Mask Parade').addProperty('ADBE Mask Atom');")
        L.append(f"mask.name = {js(mask.get('name', 'Mask'))}; mask.maskMode = {mode};")
        L.append(f"mask.inverted = {str(bool(mask.get('inverted'))).lower()};")
        L.append("var shapeObj = new Shape();")
        L.append(f"shapeObj.vertices = {js(pts)}; shapeObj.closed = true;")
        L.append("mask.property('ADBE Mask Shape').setValue(shapeObj);")
        if mask.get("feather") is not None:
            f = mask["feather"]
            L.append(f"mask.property('ADBE Mask Feather').setValue({js(f if isinstance(f, list) else [f, f])});")
        if mask.get("opacity") is not None:
            L.append(f"mask.property('ADBE Mask Opacity').setValue({mask['opacity']});")
        if mask.get("expansion") is not None:
            L.append(f"mask.property('ADBE Mask Expansion').setValue({mask['expansion']});")

    # Effects by match name with parameters.
    for effect in layer.get("effects") or []:
        match = effect["match_name"]
        L.append("try {")
        L.append(f"  var fx = layer.property('ADBE Effect Parade').addProperty({js(match)});")
        if effect.get("name"):
            L.append(f"  fx.name = {js(effect['name'])};")
        for param, value in (effect.get("params") or {}).items():
            if isinstance(value, dict) and "keyframes" in value:
                for frame, v in value["keyframes"]:
                    L.append(f"  __keyframe(fx.property({js(param)}), {frame / fps}, {js(v)}, {influence}, 0, {influence}, 0);")
            else:
                L.append(f"  fx.property({js(param)}).setValue({js(value)});")
        L.append(f"}} catch (e) {{ __errors.push({js(name + ': effect failed: ' + match)}); }}")

    # Text animators with range selector.
    for anim in layer.get("text_animators") or []:
        props = anim.get("properties") or {}
        sel = anim.get("selector") or {}
        L.append("try {")
        L.append("  var animators = layer.property('ADBE Text Properties').property('ADBE Text Animators');")
        L.append("  var animator = animators.addProperty('ADBE Text Animator');")
        L.append(f"  animator.name = {js(anim.get('name', 'Animator'))};")
        L.append("  var aprops = animator.property('ADBE Text Animator Properties');")
        mapping = {"opacity": "ADBE Text Opacity", "position": "ADBE Text Position 3D",
                   "scale": "ADBE Text Scale 3D", "rotation": "ADBE Text Rotation",
                   "tracking": "ADBE Text Tracking Amount", "fill_color": "ADBE Text Fill Color"}
        for key, value in props.items():
            if key == "fill_color":
                value = hex_rgb(value)
            L.append(f"  aprops.addProperty({js(mapping.get(key, key))}).setValue({js(value)});")
        L.append("  var selector = animator.property('ADBE Text Selectors').addProperty('ADBE Text Selector');")
        based = {"characters": 1, "characters_excluding_spaces": 2, "words": 3, "lines": 4}.get(sel.get("based_on", "characters"), 1)
        L.append(f"  __setProp(selector, ['ADBE Text Range Type2', 'Based On'], {based});")
        for field, names in (("start", ["ADBE Text Percent Start", "Start"]),
                             ("end", ["ADBE Text Percent End", "End"]),
                             ("offset", ["ADBE Text Percent Offset", "Offset"]),
                             ("smoothness", ["ADBE Text Selector Smoothness", "Smoothness"])):
            if sel.get(field) is not None:
                L.append(f"  __setProp(selector, {js(names)}, {sel[field]});")
        for frame, value in sel.get("offset_keyframes") or []:
            L.append(f"  try {{ __keyframe(selector.property('ADBE Text Percent Offset'), {frame / fps}, {value}, {influence}, 0, {influence}, 0); }} catch (e) {{}}")
        L.append(f"}} catch (e) {{ __errors.push({js(name + ': text animator failed')}); }}")

    # Typewriter reveal via editable Source Text expression.
    typing = layer.get("typing")
    if typing and t == "text":
        text = wrap_text(layer.get("text", ""), layer.get("size", 48),
                         comp["width"], layer.get("max_width")) if layer.get("wrap", True) else layer.get("text", "")
        if typing.get("duration_frames"):
            cps = max(1.0, len(text) / (typing["duration_frames"] / fps))
        else:
            cps = typing.get("chars_per_second", 18)
        cursor = typing.get("cursor", "")
        expr = (
            f"var cps = {cps}; var start = {start};\n"
            "var n = Math.max(0, Math.floor((time - start) * cps));\n"
            "var full = value.text;\n"
            f"var cursor = (n < full.length && Math.floor(time * 2) % 2 === 0) ? {js(cursor)} : '';\n"
            "full.substr(0, n) + cursor;"
        )
        L.append(f"layer.property('Source Text').expression = {js(expr)}; // typewriter reveal")

    # Transition in (cross-dissolve / wipe) on visual layers.
    trans = layer.get("transition_in") or shot.get("transition_in")
    if trans and t != "audio":
        dur = trans.get("duration_frames", 12) / fps
        if trans.get("type") == "wipe":
            angle = trans.get("angle", 90)
            L.append("try { var wipe = layer.property('ADBE Effect Parade').addProperty('ADBE Linear Wipe');")
            L.append(f"wipe.property('Wipe Angle').setValue({angle});")
            L.append(f"__keyframe(wipe.property('Transition Completion'), {start}, 100, {influence}, 0, {influence}, 0);")
            L.append(f"__keyframe(wipe.property('Transition Completion'), {start + dur}, 0, {influence}, 0, {influence}, 0);")
            L.append(f"}} catch (e) {{ __errors.push({js(name + ': wipe transition failed')}); }}")
        else:  # cross_dissolve
            L.append(f"__keyframe(layer.property('Opacity'), {start}, 0, {influence}, 0, {influence}, 0);")
            L.append(f"__keyframe(layer.property('Opacity'), {start + dur}, {layer.get('opacity', 100)}, {influence}, 0, {influence}, 0);")

    L.append("__built++;")
    L.append(f"}} catch (e) {{ __errors.push({js(name + ': ')} + e.toString()); }}")
    return L


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    try:
        manifest = json.load(open(sys.argv[1]))
    except FileNotFoundError:
        print(f"error: manifest not found: {sys.argv[1]}")
        return 2
    except json.JSONDecodeError as e:
        print(f"error: manifest is not valid JSON: {e}")
        return 2
    comp = manifest["comp"]
    fps = comp["fps"]
    # Font preflight: collect every font the manifest needs so the builder
    # can stop before creating anything if one is missing, instead of
    # laying text out with a substitute font (wrong anchor/size).
    fonts_needed, font_files = [], []
    for shot in manifest.get("shots", []):
        for layer in shot.get("layers", []):
            if layer.get("type") != "text":
                continue
            direction = layer.get("direction") or (
                "rtl" if any("\u0600" <= c <= "\u06ff" for c in layer.get("text", "")) else "ltr")
            font = layer.get("font") or ("Vazirmatn" if direction == "rtl" else None)
            if font and font not in fonts_needed:
                fonts_needed.append(font)
            if layer.get("font_file") and layer["font_file"] not in font_files:
                font_files.append(layer["font_file"])
    lines = [
        "// Generated AE project builder. Run once inside After Effects.",
        "var proj = app.project;",
        HELPERS,
        "// Font preflight: stop before building if a needed font is missing.",
        f"var __fontsNeeded = {js(fonts_needed)};",
        f"var __fontFiles = {js(font_files)};",
        "var __missingFonts = [];",
        "for (var __fi = 0; __fi < __fontFiles.length; __fi++) {",
        "  if (!(new File(__base.absoluteURI + '/' + __fontFiles[__fi])).exists)",
        "    __missingFonts.push('font file not found beside JSX: ' + __fontFiles[__fi]);",
        "}",
        "try {",
        "  if (app.fonts && app.fonts.allFonts) {",
        "    var __installed = {};",
        "    var __all = app.fonts.allFonts;",
        "    for (var __ai = 0; __ai < __all.length; __ai++) {",
        "      var __f = __all[__ai];",
        "      if (__f.familyName) __installed[__f.familyName.toLowerCase()] = true;",
        "      if (__f.postScriptName) __installed[__f.postScriptName.toLowerCase()] = true;",
        "      if (__f.fullName) __installed[__f.fullName.toLowerCase()] = true;",
        "    }",
        "    for (var __ni = 0; __ni < __fontsNeeded.length; __ni++) {",
        "      if (!__installed[__fontsNeeded[__ni].toLowerCase()])",
        "        __missingFonts.push('font not installed: ' + __fontsNeeded[__ni]);",
        "    }",
        "  }",
        "} catch (e) {} // older AE without app.fonts: font_file check above still runs",
        "if (__missingFonts.length) {",
        "  alert('AE handoff stopped before building. Missing fonts:\\n\\n' + __missingFonts.join('\\n')",
        "        + '\\n\\nInstall them (or fix font_file paths) and run the builder again.');",
        "  throw new Error('Missing fonts: ' + __missingFonts.join('; '));",
        "}",
        "app.beginUndoGroup('Build editable project');",
        f"var comp = proj.items.addComp({js(manifest.get('project', 'edit'))}, "
        f"{comp['width']}, {comp['height']}, 1, {comp['duration_frames'] / fps}, {fps});",
        # Comp motion blur on by default; manifest can override.
        f"comp.motionBlur = {str(bool(comp.get('motion_blur', True))).lower()};",
        f"try {{ comp.shutterAngle = {comp.get('shutter_angle', 180)}; }} catch (e) {{}}",
        f"try {{ comp.motionBlurSamplesPerFrame = {comp.get('motion_blur_samples', 16)}; }} catch (e) {{}}",
    ]
    for marker in manifest.get("markers", []):
        lines.append(
            f"comp.markerProperty.setValueAtTime({marker['frame'] / fps}, "
            f"new MarkerValue({js(marker['label'])}));")
    expected = 0
    for shot in manifest.get("shots", []):
        lines.append(f"// {shot['name']}")
        for layer in shot.get("layers", []):
            expected += 1
            lines += layer_js(layer, shot, comp, fps)
    lines += [
        "comp.openInViewer();",
        "app.endUndoGroup();",
        "// Self-check: report anything that failed to build.",
        f"if (__errors.length || __built !== {expected}) {{",
        f"  alert('AE handoff self-check: built ' + __built + ' of {expected} layers.\\n\\n' + __errors.join('\\n'));",
        "}",
    ]
    open(sys.argv[2], "w").write("\n".join(lines) + "\n")
    print(f"wrote {sys.argv[2]} with {len(lines)} lines, {expected} layers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
