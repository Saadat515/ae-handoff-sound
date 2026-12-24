#!/usr/bin/env python3
"""Validate an AE handoff manifest before generating the builder.

Usage: manifest_validate.py <manifest.json> [--assets-dir <dir>]

Checks required fields, composition values, shot/layer frame ranges,
duplicate layer names, unknown layer types, unknown effect match names,
shape/mask/text-animator/transition/typing/mute field shapes, marker and
sound-cue frames, and asset paths (relative, no parent escapes; existence
only when --assets-dir is given). Exit 0 = valid (warnings allowed),
1 = errors. This catches manifest mistakes before After Effects; it does
not replace running the builder once inside AE.
"""
import json
import os
import sys

LAYER_TYPES = {"text", "footage", "image", "audio", "solid", "shape", "null", "adjustment"}
KNOWN_EFFECTS = {
    "ADBE Gaussian Blur 2", "ADBE Drop Shadow", "ADBE Glo2", "ADBE Tint",
    "ADBE HUE SATURATION", "ADBE Brightness & Contrast 2", "ADBE CurvesCustom",
    "ADBE Vibrance", "ADBE Linear Wipe", "ADBE Fill", "ADBE Tritone",
    "ADBE Sharpen", "ADBE Noise", "ADBE Lens Flare", "ADBE Fractal Noise",
    "ADBE Color Balance (HLS)", "ADBE Photo Filter", "ADBE Levels2",
}
TRANSITIONS = {"cross_dissolve", "wipe"}
MASK_MODES = {"add", "subtract", "intersect", "difference", "none"}
SHAPE_KINDS = {"rounded_rect", "rect", "ellipse"}


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    assets_dir = None
    if "--assets-dir" in sys.argv:
        assets_dir = sys.argv[sys.argv.index("--assets-dir") + 1]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if args else 2
    try:
        m = json.load(open(args[0]))
    except Exception as e:
        print(f"ERROR: cannot read manifest JSON: {e}")
        return 1

    errors, warnings = [], []

    def err(msg):
        errors.append(msg)

    def warn(msg):
        warnings.append(msg)

    comp = m.get("comp")
    if not isinstance(comp, dict):
        err("comp: missing or not an object")
        comp = {}
    for field in ("width", "height", "fps", "duration_frames"):
        if not isinstance(comp.get(field), (int, float)) or comp[field] <= 0:
            err(f"comp.{field}: required positive number")
    # Base comp is delivery size (Reels 1080x1920), never 2K/4K footage size.
    cw, ch = comp.get("width"), comp.get("height")
    if isinstance(cw, (int, float)) and isinstance(ch, (int, float)):
        if max(cw, ch) > 1920 and not comp.get("allow_large"):
            err(f"comp {cw}x{ch}: base comp must be delivery size (Reels 1080x1920), "
                "not 2K/4K; scale footage down, or set comp.allow_large if the editor asked")
        elif abs(cw / ch - 9 / 16) < 0.01 and (cw, ch) != (1080, 1920):
            warn(f"comp {cw}x{ch}: 9:16 delivery base is 1080x1920")
    duration = comp.get("duration_frames", 0)
    if comp.get("motion_blur") is not None and not isinstance(comp["motion_blur"], bool):
        err("comp.motion_blur: must be true or false")

    shots = m.get("shots")
    if not isinstance(shots, list) or not shots:
        err("shots: required non-empty list")
        shots = []

    seen_names = set()
    for shot in shots:
        sname = shot.get("name", "<unnamed shot>")
        s_in, s_out = shot.get("in_frame"), shot.get("out_frame")
        for label, val in (("in_frame", s_in), ("out_frame", s_out)):
            if not isinstance(val, (int, float)):
                err(f"{sname}.{label}: required number")
        if isinstance(s_in, (int, float)) and isinstance(s_out, (int, float)):
            if s_in < 0 or s_out > duration or s_in >= s_out:
                err(f"{sname}: frame range {s_in}-{s_out} outside 0-{duration} or empty")
        trans = shot.get("transition_in")
        if trans is not None:
            if trans.get("type") not in TRANSITIONS:
                err(f"{sname}.transition_in.type: must be one of {sorted(TRANSITIONS)}")
            if not isinstance(trans.get("duration_frames", 12), (int, float)) or trans.get("duration_frames", 12) <= 0:
                err(f"{sname}.transition_in.duration_frames: positive number required")

        for layer in shot.get("layers") or []:
            name = layer.get("name")
            if not name:
                err(f"{sname}: layer without name")
                name = "<unnamed>"
            if name in seen_names:
                warn(f"{name}: duplicate layer name")
            seen_names.add(name)
            ltype = layer.get("type")
            if ltype not in LAYER_TYPES:
                err(f"{name}: unknown layer type {ltype!r} (allowed: {sorted(LAYER_TYPES)})")
            l_in = layer.get("in_frame", s_in)
            l_out = layer.get("out_frame", s_out)
            if isinstance(l_in, (int, float)) and isinstance(l_out, (int, float)):
                if l_in < 0 or l_out > duration or l_in >= l_out:
                    err(f"{name}: frame range {l_in}-{l_out} outside 0-{duration} or empty")
            source_in = layer.get("source_in_frame")
            if source_in is not None:
                if not isinstance(source_in, (int, float)) or isinstance(source_in, bool) or source_in < 0:
                    err(f"{name}.source_in_frame: non-negative number required (source trim-in, in comp frames)")
                elif ltype not in ("footage", "audio"):
                    err(f"{name}.source_in_frame: only footage/audio layers have a source to trim")
            if layer.get("motion_blur") is not None and not isinstance(layer["motion_blur"], bool):
                err(f"{name}.motion_blur: must be true or false")
            if layer.get("mute") is not None and not isinstance(layer["mute"], bool):
                err(f"{name}.mute: must be true or false")
            if ltype == "text" and not layer.get("text"):
                err(f"{name}: text layer requires text")
            if ltype in ("footage", "image", "audio"):
                asset = layer.get("asset")
                if not asset:
                    err(f"{name}: {ltype} layer requires asset path")
                else:
                    if os.path.isabs(asset) or ".." in asset.split("/"):
                        err(f"{name}: asset must be a relative path inside the project: {asset}")
                    elif assets_dir and not os.path.exists(os.path.join(assets_dir, asset)):
                        warn(f"{name}: asset not found under {assets_dir}: {asset}")
            if ltype == "shape":
                shape = layer.get("shape") or {}
                if shape.get("kind", "rounded_rect") not in SHAPE_KINDS:
                    err(f"{name}.shape.kind: must be one of {sorted(SHAPE_KINDS)}")
                size = shape.get("size")
                if size is not None and not (isinstance(size, list) and len(size) == 2):
                    err(f"{name}.shape.size: [width, height] required")
            for mask in layer.get("masks") or []:
                if mask.get("mode", "add") not in MASK_MODES:
                    err(f"{name}: mask mode must be one of {sorted(MASK_MODES)}")
                if not mask.get("path") and not mask.get("rect"):
                    err(f"{name}: mask requires path [[x,y],...] or rect [x,y,w,h]")
                if mask.get("path") and len(mask["path"]) < 3:
                    err(f"{name}: mask path needs at least 3 points")
            for effect in layer.get("effects") or []:
                match = effect.get("match_name")
                if not match:
                    err(f"{name}: effect requires match_name")
                elif match not in KNOWN_EFFECTS and not m.get("allow_custom_effects"):
                    err(f"{name}: unknown effect match name {match!r}; "
                        "fix it or set allow_custom_effects: true for plugins")
                if effect.get("params") is not None and not isinstance(effect["params"], dict):
                    err(f"{name}: effect params must be an object")
            for anim in layer.get("text_animators") or []:
                if ltype != "text":
                    err(f"{name}: text_animators only on text layers")
                if not (anim.get("properties")):
                    warn(f"{name}: text animator without properties does nothing")
                sel = anim.get("selector") or {}
                for field in ("start", "end", "offset"):
                    if sel.get(field) is not None and not (-100 <= sel[field] <= 100):
                        warn(f"{name}: selector {field}={sel[field]} outside -100..100")
            direction = layer.get("direction")
            if direction is not None and direction not in ("ltr", "rtl"):
                err(f"{name}: direction {direction!r} must be ltr or rtl")
            if ltype == "text" and direction == "rtl" and not layer.get("font"):
                warn(f"{name}: RTL text without font defaults to Vazirmatn; install it or anchor/size may shift")
            font_file = layer.get("font_file")
            if font_file:
                root = assets_dir or os.path.dirname(os.path.abspath(args[0]))
                if not os.path.isfile(os.path.join(root, font_file)):
                    err(f"{name}: font_file not found: {font_file} (missing font shifts anchor/size)")
            align = layer.get("align")
            if align is not None and align not in ("left", "center", "right"):
                err(f"{name}: align {align!r} must be left, center or right")
            typing = layer.get("typing")
            if typing is not None:
                if ltype != "text":
                    err(f"{name}: typing only on text layers")
                if not typing.get("duration_frames") and not typing.get("chars_per_second"):
                    warn(f"{name}: typing without duration_frames/chars_per_second uses default speed")
            for key, keys in (layer.get("keyframes") or {}).items():
                frames = []
                for k in keys:
                    if isinstance(k, dict) and isinstance(k.get("frame"), (int, float)):
                        frames.append(k["frame"])
                        for side in ("ease_in", "ease_out"):
                            inf = (k.get(side) or {}).get("influence")
                            if inf is not None and not (0.1 <= inf <= 100):
                                err(f"{name}.keyframes.{key}: {side} influence {inf} outside 0.1-100")
                    elif isinstance(k, list) and k:
                        frames.append(k[0])
                    else:
                        err(f"{name}.keyframes.{key}: entry must be [frame, value] or {{frame, value, ease_in, ease_out}}")
                if frames != sorted(frames):
                    warn(f"{name}.keyframes.{key}: frames not in ascending order")
                for f in frames:
                    if f < 0 or f > duration:
                        err(f"{name}.keyframes.{key}: frame {f} outside 0-{duration}")

    for marker in m.get("markers") or []:
        if not isinstance(marker.get("frame"), (int, float)) or not (0 <= marker["frame"] <= duration):
            err(f"marker {marker.get('label')!r}: frame outside 0-{duration}")
    for cue in m.get("sound_cues") or []:
        if not isinstance(cue.get("frame"), (int, float)) or not (0 <= cue["frame"] <= duration):
            err(f"sound cue {cue.get('label')!r}: frame outside 0-{duration}")
        if not cue.get("type"):
            warn(f"sound cue {cue.get('label')!r}: missing type")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    layers = sum(len(s.get("layers") or []) for s in shots)
    print(f"{'INVALID' if errors else 'VALID'}: {len(shots)} shots, {layers} layers, "
          f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
