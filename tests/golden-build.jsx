// Generated AE project builder. Run once inside After Effects.
var proj = app.project;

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

// Font preflight: stop before building if a needed font is missing.
var __fontsNeeded = ["Fraunces", "Inter"];
var __fontFiles = [];
var __missingFonts = [];
for (var __fi = 0; __fi < __fontFiles.length; __fi++) {
  if (!(new File(__base.absoluteURI + '/' + __fontFiles[__fi])).exists)
    __missingFonts.push('font file not found beside JSX: ' + __fontFiles[__fi]);
}
try {
  if (app.fonts && app.fonts.allFonts) {
    var __installed = {};
    var __all = app.fonts.allFonts;
    for (var __ai = 0; __ai < __all.length; __ai++) {
      var __f = __all[__ai];
      if (__f.familyName) __installed[__f.familyName.toLowerCase()] = true;
      if (__f.postScriptName) __installed[__f.postScriptName.toLowerCase()] = true;
      if (__f.fullName) __installed[__f.fullName.toLowerCase()] = true;
    }
    for (var __ni = 0; __ni < __fontsNeeded.length; __ni++) {
      if (!__installed[__fontsNeeded[__ni].toLowerCase()])
        __missingFonts.push('font not installed: ' + __fontsNeeded[__ni]);
    }
  }
} catch (e) {} // older AE without app.fonts: font_file check above still runs
if (__missingFonts.length) {
  alert('AE handoff stopped before building. Missing fonts:\n\n' + __missingFonts.join('\n')
        + '\n\nInstall them (or fix font_file paths) and run the builder again.');
  throw new Error('Missing fonts: ' + __missingFonts.join('; '));
}
app.beginUndoGroup('Build editable project');
var comp = proj.items.addComp("bloom-reel", 1080, 1350, 1, 10.0, 30);
comp.motionBlur = true;
try { comp.shutterAngle = 180; } catch (e) {}
try { comp.motionBlurSamplesPerFrame = 16; } catch (e) {}
comp.markerProperty.setValueAtTime(0.0, new MarkerValue("downbeat hook"));
comp.markerProperty.setValueAtTime(5.0, new MarkerValue("flowers could speak"));
// shot01_hook
try { // VID_rose
var __file = new File(__base.absoluteURI + '/' + "01_footage/shot01_loop.mp4");
var layer;
if (__file.exists) {
  var item = proj.importFile(new ImportOptions(__file));
  layer = comp.layers.add(item);
} else {
  __errors.push("VID_rose: missing asset 01_footage/shot01_loop.mp4");
  layer = comp.layers.addSolid([1,0,1], "MISSING_VID_rose", 1080, 1350, 1);
}
layer.name = "VID_rose";
layer.startTime = 0.0; layer.inPoint = 0.0; layer.outPoint = 5.0;
try { layer.motionBlur = true; } catch (e) {}
try { layer.audioEnabled = false; } catch (e) {} // muted in manifest
layer.property('Position').setValue([540, 900]);
layer.property('Scale').setValue([100, 100]);
var mask = layer.property('ADBE Mask Parade').addProperty('ADBE Mask Atom');
mask.name = "soft vignette"; mask.maskMode = MaskMode.ADD;
mask.inverted = false;
var shapeObj = new Shape();
shapeObj.vertices = [[40, 40], [1040, 40], [1040, 1310], [40, 1310]]; shapeObj.closed = true;
mask.property('ADBE Mask Shape').setValue(shapeObj);
mask.property('ADBE Mask Feather').setValue([60, 60]);
mask.property('ADBE Mask Opacity').setValue(100);
try {
  var fx = layer.property('ADBE Effect Parade').addProperty("ADBE Gaussian Blur 2");
  fx.name = "soften";
  __keyframe(fx.property("Blurriness"), 0.0, 12, 50, 0, 50, 0);
  __keyframe(fx.property("Blurriness"), 1.0, 0, 50, 0, 50, 0);
  fx.property("Repeat Edge Pixels").setValue(true);
} catch (e) { __errors.push("VID_rose: effect failed: ADBE Gaussian Blur 2"); }
__built++;
} catch (e) { __errors.push("VID_rose: " + e.toString()); }
try { // SHP_pill
var layer = comp.layers.addShape();
var grp = layer.property('ADBE Root Vectors Group').addProperty('ADBE Vector Group');
var contents = grp.property('ADBE Vectors Group');
var prim = contents.addProperty('ADBE Vector Shape - Rect');
__setProp(prim, ['ADBE Vector Rect Size'], [760, 110]);
__setProp(prim, ['ADBE Vector Rect Roundness'], 55);
var fill = contents.addProperty('ADBE Vector Graphic - Fill');
__setProp(fill, ['ADBE Vector Fill Color'], [1.0, 0.9647, 0.9255]);
__setProp(fill, ['ADBE Vector Fill Opacity'], 92);
var stroke = contents.addProperty('ADBE Vector Graphic - Stroke');
__setProp(stroke, ['ADBE Vector Stroke Color'], [0.702, 0.3294, 0.2471]);
__setProp(stroke, ['ADBE Vector Stroke Width'], 3);
layer.name = "SHP_pill";
layer.startTime = 0.0; layer.inPoint = 0.0; layer.outPoint = 5.0;
try { layer.motionBlur = true; } catch (e) {}
layer.property('Position').setValue([540, 320]);
__keyframe(layer.property("Opacity"), 0.2, 0, 50, 0, 15, 0);
__keyframe(layer.property("Opacity"), 0.6, 100, 85, 0, 50, 0);
__keyframe(layer.property("Scale"), 0.2, [60, 60], 50, 0, 15, 0);
__keyframe(layer.property("Scale"), 0.8, [100, 100], 85, 0, 50, 0);
try {
  var fx = layer.property('ADBE Effect Parade').addProperty("ADBE Drop Shadow");
  fx.name = "pill shadow";
  fx.property("Distance").setValue(14);
  fx.property("Opacity").setValue(90);
  fx.property("Shadow Color").setValue([0.2, 0.1, 0.08]);
  fx.property("Softness").setValue(28);
} catch (e) { __errors.push("SHP_pill: effect failed: ADBE Drop Shadow"); }
__built++;
} catch (e) { __errors.push("SHP_pill: " + e.toString()); }
try { // TXT_hook
var layer = comp.layers.addText("She doesn't love flowers\nbecause they're pretty.");
var doc = layer.property('Source Text').value;
doc.fontSize = 64;
try { doc.font = "Fraunces"; } catch (e) { __errors.push("TXT_hook: font not found: Fraunces (anchor/size may shift until installed)"); }
doc.fillColor = [0.702, 0.3294, 0.2471];
doc.justification = ParagraphJustification.CENTER_JUSTIFY;
layer.property('Source Text').setValue(doc);
var __rect = layer.sourceRectAtTime(0, false);
layer.property('Anchor Point').setValue([__rect.left + __rect.width / 2, __rect.top + __rect.height / 2]);
layer.name = "TXT_hook";
layer.startTime = 0.0; layer.inPoint = 0.0; layer.outPoint = 5.0;
try { layer.motionBlur = true; } catch (e) {}
layer.property('Position').setValue([540, 360]);
__keyframe(layer.property("Opacity"), 0.2, 0, 50, 0, 15, 0);
__keyframe(layer.property("Opacity"), 0.6666666666666666, 100, 85, 0, 50, 0);
__keyframe(layer.property("Position"), 0.2, [540, 430], 50, 0, 15, 0);
__keyframe(layer.property("Position"), 0.8, [540, 360], 85, 0, 50, 0);
__keyframe(layer.property("Rotation"), 0.2, -2, 50, 0, 15, 0);
__keyframe(layer.property("Rotation"), 0.8, 0, 85, 0, 50, 0);
try {
  var animators = layer.property('ADBE Text Properties').property('ADBE Text Animators');
  var animator = animators.addProperty('ADBE Text Animator');
  animator.name = "word rise";
  var aprops = animator.property('ADBE Text Animator Properties');
  aprops.addProperty("ADBE Text Opacity").setValue(0);
  aprops.addProperty("ADBE Text Position 3D").setValue([0, 36]);
  var selector = animator.property('ADBE Text Selectors').addProperty('ADBE Text Selector');
  __setProp(selector, ['ADBE Text Range Type2', 'Based On'], 3);
  __setProp(selector, ["ADBE Text Percent Start", "Start"], 0);
  __setProp(selector, ["ADBE Text Percent End", "End"], 100);
  __setProp(selector, ["ADBE Text Percent Offset", "Offset"], -100);
  __setProp(selector, ["ADBE Text Selector Smoothness", "Smoothness"], 60);
  try { __keyframe(selector.property('ADBE Text Percent Offset'), 0.2, -100, 50, 0, 50, 0); } catch (e) {}
  try { __keyframe(selector.property('ADBE Text Percent Offset'), 1.2, 100, 50, 0, 50, 0); } catch (e) {}
} catch (e) { __errors.push("TXT_hook: text animator failed"); }
__built++;
} catch (e) { __errors.push("TXT_hook: " + e.toString()); }
try { // TXT_type
var layer = comp.layers.addText("Once, flowers could speak.");
var doc = layer.property('Source Text').value;
doc.fontSize = 44;
try { doc.font = "Inter"; } catch (e) { __errors.push("TXT_type: font not found: Inter (anchor/size may shift until installed)"); }
doc.fillColor = [0.2, 0.2, 0.2];
doc.justification = ParagraphJustification.CENTER_JUSTIFY;
layer.property('Source Text').setValue(doc);
var __rect = layer.sourceRectAtTime(0, false);
layer.property('Anchor Point').setValue([__rect.left + __rect.width / 2, __rect.top + __rect.height / 2]);
layer.name = "TXT_type";
layer.startTime = 1.3333333333333333; layer.inPoint = 1.3333333333333333; layer.outPoint = 5.0;
try { layer.motionBlur = true; } catch (e) {}
layer.property('Position').setValue([540, 520]);
layer.property('Source Text').expression = "var cps = 17.333333333333332; var start = 1.3333333333333333;\nvar n = Math.max(0, Math.floor((time - start) * cps));\nvar full = value.text;\nvar cursor = (n < full.length && Math.floor(time * 2) % 2 === 0) ? \"|\" : '';\nfull.substr(0, n) + cursor;"; // typewriter reveal
__built++;
} catch (e) { __errors.push("TXT_type: " + e.toString()); }
try { // MUS_bed
var __file = new File(__base.absoluteURI + '/' + "03_audio/music/piano-bed.wav");
var layer;
if (__file.exists) {
  var item = proj.importFile(new ImportOptions(__file));
  layer = comp.layers.add(item);
} else {
  __errors.push("MUS_bed: missing asset 03_audio/music/piano-bed.wav");
  layer = comp.layers.addSolid([1,0,1], "MISSING_MUS_bed", 1080, 1350, 1);
}
layer.name = "MUS_bed";
layer.startTime = 0.0; layer.inPoint = 0.0; layer.outPoint = 5.0;
try { layer.property('Audio Levels').setValue([-18, -18]); } catch (e) {}
__built++;
} catch (e) { __errors.push("MUS_bed: " + e.toString()); }
// shot02_hands
try { // VID_hands
var __file = new File(__base.absoluteURI + '/' + "01_footage/shot02_loop.mp4");
var layer;
if (__file.exists) {
  var item = proj.importFile(new ImportOptions(__file));
  layer = comp.layers.add(item);
} else {
  __errors.push("VID_hands: missing asset 01_footage/shot02_loop.mp4");
  layer = comp.layers.addSolid([1,0,1], "MISSING_VID_hands", 1080, 1350, 1);
}
layer.name = "VID_hands";
layer.startTime = 5.0; layer.inPoint = 5.0; layer.outPoint = 10.0;
try { layer.motionBlur = true; } catch (e) {}
try { layer.audioEnabled = false; } catch (e) {} // muted in manifest
layer.property('Position').setValue([540, 675]);
try { var __s = Math.max(1080 / layer.source.width, 1350 / layer.source.height) * 100; layer.property('Scale').setValue([__s, __s]); } catch (e) {}
__keyframe(layer.property("Position"), 5.0, [540, 700], 50, 0, 50, 0);
__keyframe(layer.property("Position"), 10.0, [540, 675], 50, 0, 50, 0);
__keyframe(layer.property("Scale"), 5.0, [104, 104], 50, 0, 50, 0);
__keyframe(layer.property("Scale"), 10.0, [100, 100], 50, 0, 50, 0);
__keyframe(layer.property('Opacity'), 5.0, 0, 50, 0, 50, 0);
__keyframe(layer.property('Opacity'), 5.4, 100, 50, 0, 50, 0);
__built++;
} catch (e) { __errors.push("VID_hands: " + e.toString()); }
try { // TXT_hands
var layer = comp.layers.addText("A bouquet was a letter you could\nhold.");
var doc = layer.property('Source Text').value;
doc.fontSize = 56;
try { doc.font = "Fraunces"; } catch (e) { __errors.push("TXT_hands: font not found: Fraunces (anchor/size may shift until installed)"); }
doc.fillColor = [0.702, 0.3294, 0.2471];
doc.justification = ParagraphJustification.CENTER_JUSTIFY;
layer.property('Source Text').setValue(doc);
var __rect = layer.sourceRectAtTime(0, false);
layer.property('Anchor Point').setValue([__rect.left + __rect.width / 2, __rect.top + __rect.height / 2]);
layer.name = "TXT_hands";
layer.startTime = 5.0; layer.inPoint = 5.0; layer.outPoint = 10.0;
try { layer.motionBlur = true; } catch (e) {}
layer.property('Position').setValue([540, 300]);
try { var wipe = layer.property('ADBE Effect Parade').addProperty('ADBE Linear Wipe');
wipe.property('Wipe Angle').setValue(90);
__keyframe(wipe.property('Transition Completion'), 5.0, 100, 50, 0, 50, 0);
__keyframe(wipe.property('Transition Completion'), 5.5, 0, 50, 0, 50, 0);
} catch (e) { __errors.push("TXT_hands: wipe transition failed"); }
__built++;
} catch (e) { __errors.push("TXT_hands: " + e.toString()); }
comp.openInViewer();
app.endUndoGroup();
// Self-check: report anything that failed to build.
if (__errors.length || __built !== 7) {
  alert('AE handoff self-check: built ' + __built + ' of 7 layers.\n\n' + __errors.join('\n'));
}
