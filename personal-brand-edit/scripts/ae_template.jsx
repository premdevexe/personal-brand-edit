// Built by personal-brand-edit. Run inside After Effects: File > Scripts > Run Script File.
// Everything it makes is a normal editable layer in a new folder of the open project. It renders and saves nothing.
(function () {
var P = /*PLAN*/null;
var W = P.width, H = P.height, FPS = P.fps, B = P.brand, HERE = File($.fileName).parent, missing = [], notes = [];
function rgb(h) { return [parseInt(h.substr(1, 2), 16) / 255, parseInt(h.substr(3, 2), 16) / 255, parseInt(h.substr(5, 2), 16) / 255]; }
var ACC = rgb(B.accent), DARK = rgb(B.dark), LIGHT = rgb(B.light), PAPER = rgb(B.paper);
app.beginUndoGroup("personal-brand-edit build");
var ROOT = app.project.items.addFolder("PERSONAL BRAND EDIT - " + P.name), MEDIA = app.project.items.addFolder("media"), SCENES = app.project.items.addFolder("scenes");
MEDIA.parentFolder = ROOT; SCENES.parentFolder = ROOT;

function media(path) {
  if (!path) return null;
  var f = new File(path); if (!f.exists) f = new File(HERE.fsName + "/" + path);
  if (!f.exists) { missing.push(path); return null; }
  var it = app.project.importFile(new ImportOptions(f)); it.parentFolder = MEDIA; return it;
}
function comp(name, d, folder) {
  var c = app.project.items.addComp(name, W, H, 1, Math.max(d, 1 / FPS), FPS);
  c.parentFolder = folder; c.motionBlur = true; c.shutterAngle = 180; return c;
}
function T(l, n) { return l.property("ADBE Transform Group").property("ADBE " + n); }
// keys = [[time, value], ...]; soft arrival on every key unless hard is true
function keys(p, k, hard) {
  var i, n, e, a, t = p.propertyValueType;
  for (i = 0; i < k.length; i++) p.setValueAtTime(k[i][0], k[i][1]);
  if (hard) return;
  n = (t === PropertyValueType.ThreeD || t === PropertyValueType.TwoD) ? p.value.length : 1;
  for (i = 1; i <= p.numKeys; i++) {
    a = []; for (e = 0; e < n; e++) a.push(new KeyframeEase(0, 75));
    try { p.setTemporalEaseAtKey(i, a, a); } catch (x) {}
  }
}
function solid(c, col, name) { var l = c.layers.addSolid(col, name, W, H, 1, c.duration); l.source.parentFolder = MEDIA; return l; }
function effect(l, match) { try { return l.property("ADBE Effect Parade").addProperty(match); } catch (x) { notes.push("effect not available: " + match); return null; } }
function poly(v) { var s = new Shape(); s.vertices = v; s.closed = true; return s; }
function mask(l, v, feather) {
  var m = l.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
  m.property("ADBE Mask Shape").setValue(poly(v));
  if (feather) m.property("ADBE Mask Feather").setValue([feather, feather]);
  return m;
}
function shape(c, name, x, y) { var l = c.layers.addShape(); l.name = name; T(l, "Position").setValue([x, y]); l.motionBlur = true; return l; }
// kind "Rect" or "Ellipse"; fill or stroke colour may be null
function draw(l, kind, w, h, fill, stroke, sw, round) {
  var g = l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group"), s, q;
  s = g.addProperty("ADBE Vector Shape - " + kind); s.property("ADBE Vector " + kind + " Size").setValue([w, h]);
  if (round && kind === "Rect") s.property("ADBE Vector Rect Roundness").setValue(round);
  if (stroke) { q = g.addProperty("ADBE Vector Graphic - Stroke"); q.property("ADBE Vector Stroke Color").setValue(stroke); q.property("ADBE Vector Stroke Width").setValue(sw); }
  if (fill) { q = g.addProperty("ADBE Vector Graphic - Fill"); q.property("ADBE Vector Fill Color").setValue(fill); }
  return s;
}
function text(c, str, font, size, col, just, x, y) {
  var l = c.layers.addText(str), p = l.property("ADBE Text Properties").property("ADBE Text Document"), d = p.value;
  d.resetCharStyle(); d.font = font; d.fontSize = size; d.applyFill = true; d.fillColor = col; d.applyStroke = false;
  d.tracking = P.tamil_font === font ? 0 : -20;
  d.justification = just === "left" ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY;
  p.setValue(d);
  if (p.value.font !== font) missing.push("font " + font);
  l.name = str; l.motionBlur = true; T(l, "Position").setValue([x, y]); return l;
}
// letters (or words for Tamil) arrive one after another
function animator(l, props, t0, t1, byWord, ramp) {
  var a = l.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator"), i, s, adv, ok = false;
  for (i = 0; i < props.length; i++) a.property("ADBE Text Animator Properties").addProperty(props[i][0]).setValue(props[i][1]);
  s = a.property("ADBE Text Selectors").addProperty("ADBE Text Selector"); adv = s.property("ADBE Text Range Advanced");
  if (byWord) try { adv.property("ADBE Text Range Type2").setValue(3); } catch (x) { notes.push("set Based On to Words by hand: " + l.name); }
  if (ramp) try { adv.property("ADBE Text Range Shape").setValue(2); ok = true; } catch (y) {}
  if (ok) keys(s.property("ADBE Text Percent Offset"), [[t0, -100], [t1, 100]], true);
  else { if (!ramp) adv.property("ADBE Text Selector Smoothness").setValue(0); keys(s.property("ADBE Text Percent Start"), [[t0, 0], [t1, 100]], true); }
  return a;
}
function line(c, L, b) {
  var l = text(c, L.text, L.font, L.px, L.accent ? ACC : (b.scene === "paper" ? DARK : LIGHT), L.just, L.x, L.y);
  var r = l.sourceRectAtTime(0, false), n = L.words ? L.text.split(" ").length * 3 : L.text.length, t1 = L.t + Math.min(.6, .22 + .025 * n), s = L.px, a, q, k;
  l.inPoint = L.t;
  if (L.anim === "type") {
    t1 = L.t + Math.min(b.d - L.t, .055 * L.text.length);
    animator(l, [["ADBE Text Opacity", 0]], L.t, t1, L.words, false);
    k = shape(c, "cursor", 0, L.y - s * .32); draw(k, "Rect", Math.max(5, s * .05), s * .95, ACC, null, 0, 0); k.inPoint = Math.max(0, L.t - .15);
    q = L.x + r.left;
    keys(T(k, "Position"), [[L.t, [q, L.y - s * .32]], [t1, [q + r.width + s * .12, L.y - s * .32]]], true);
    T(k, "Opacity").expression = "time < " + t1 + " ? 100 : (Math.floor(time * 3) % 2 ? 0 : 100)";
  } else if (L.anim === "blur") {
    animator(l, [["ADBE Text Position 3D", [s * .4, 0, 0]], ["ADBE Text Blur", [s * .5, 0]], ["ADBE Text Opacity", 0]], L.t, t1, L.words, true);
  } else if (L.anim === "flip") {
    try { l.threeDPerChar = true; } catch (x) { l.threeDLayer = true; }
    animator(l, [["ADBE Text Rotation X", -90], ["ADBE Text Opacity", 0]], L.t, t1, L.words, true);
  } else {
    mask(l, [[r.left - s, r.top - s * .35], [r.left + r.width + s, r.top - s * .35], [r.left + r.width + s, s * .32], [r.left - s, s * .32]], 0);
    animator(l, [["ADBE Text Position 3D", [0, s * 1.3, 0]], ["ADBE Text Rotation", 9]], L.t, t1, L.words, true);
  }
  if (L.wave) {
    a = l.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");
    a.property("ADBE Text Animator Properties").addProperty("ADBE Text Position 3D").setValue([0, s * .07, 0]);
    a.property("ADBE Text Selectors").addProperty("ADBE Text Expressible Selector").property("ADBE Text Expressible Amount").expression =
      "100 * Math.sin(time * 6 - textIndex * .7) * linear(time, " + t1 + ", " + (t1 + .3) + ", 0, 1)";
  }
  if (b.exit && b.scene !== "dark") keys(T(l, "Opacity"), [[b.d - .12, 100], [b.d - 1 / FPS, 0]], true);
  return { layer: l, rect: r, end: t1, L: L };
}
function underline(c, o, t) {
  var w = o.rect.width, x = o.L.x + o.rect.left, l = shape(c, "underline", x, o.L.y + o.L.px * .36);
  draw(l, "Rect", w, 7, ACC, null, 0, 3); T(l, "Anchor Point").setValue([-w / 2, 0]);
  keys(T(l, "Scale"), [[t, [0, 100]], [t + .3, [100, 100]]]); l.inPoint = t; return l;
}

// ---- speech cut: the only place the footage is trimmed ----
var foot = media(P.footage), total = 0, i, j;
for (i = 0; i < P.cuts.length; i++) total += P.cuts[i].out - P.cuts[i]["in"];
var END = P.beats[P.beats.length - 1].t + P.beats[P.beats.length - 1].d;
var TALK = comp("TALK (cut + grade here)", Math.max(total, END), ROOT), at = 0, l, z;
if (foot) for (i = 0; i < P.cuts.length; i++) {
  l = TALK.layers.add(foot); l.startTime = at - P.cuts[i]["in"]; l.inPoint = at; at += P.cuts[i].out - P.cuts[i]["in"]; l.outPoint = at;
  z = 100 * Math.max(W / foot.width, H / foot.height); T(l, "Scale").setValue([z, z]);
  if (l.hasAudio) keys(l.property("ADBE Audio Group").property("ADBE Audio Levels"), [[l.inPoint, [-40, -40]], [l.inPoint + .02, [0, 0]], [l.outPoint - .02, [0, 0]], [l.outPoint, [-40, -40]]], true);
}
l = solid(TALK, [1, 1, 1], "GRADE"); l.adjustmentLayer = true; effect(l, "ADBE Lumetri");

function talk(c, b) {
  var l = c.layers.add(TALK), z = 100 * (b.zoom || 1), f = [P.face[0] * W, P.face[1] * H], s = T(l, "Scale");
  l.startTime = -b.t; if (l.hasAudio) l.audioEnabled = false; l.motionBlur = true; T(l, "Anchor Point").setValue(f); T(l, "Position").setValue(f);
  if (b.settle) keys(s, [[0, [z * 1.14, z * 1.14]], [.4, [z, z]]]); else keys(s, [[0, [z, z]], [b.d, [z * 1.025, z * 1.025]]], true);
  return l;
}
function shade(c, b) {
  if (!b.lines || !b.lines.length) return;
  var l = solid(c, [DARK[0], DARK[1], DARK[2]], "shade"), top = b.place === "top", y0 = top ? -H * .3 : H * .8, y1 = top ? H * .2 : H * 1.3;
  mask(l, [[-W, y0], [W * 2, y0], [W * 2, y1], [-W, y1]], H * .3); T(l, "Opacity").setValue(78);
}
function words(c, b) {           // question words drift round the speaker
  var n = b.words.length, k, m, l;
  for (k = 0; k < 2; k++) for (m = 0; m < n; m++) {
    l = text(c, b.words[m], P.font_small, W * .055, LIGHT, "center", 0, 0); l.name = "float " + b.words[m];
    T(l, "Position").expression = "a = " + (m / n * 6.283 + k) + " + time * .7; [" + W / 2 + " + Math.sin(a) * " + W * .52 + ", " + H * (k ? .62 : .2) + " + Math.cos(a) * " + H * .035 + "]";
    T(l, "Scale").expression = "a = " + (m / n * 6.283 + k) + " + time * .7; s = linear(Math.cos(a), -1, 1, 55, 115); [s, s]";
    T(l, "Opacity").expression = "a = " + (m / n * 6.283 + k) + " + time * .7; linear(Math.cos(a), -1, 1, 20, 100) * linear(time, 0, .3, 0, 1) * linear(time, " + (b.d - .25) + ", " + b.d + ", 1, 0)";
  }
}
function rings(c, b) {
  var k, l, t = .5, x = P.face[0] * W, y = P.face[1] * H;
  for (k = 0; t < b.d; k++, t += .3) {
    l = shape(c, "ring", x, y); draw(l, "Ellipse", W * .8, W * .8, null, k % 2 ? LIGHT : ACC, 5, 0); l.inPoint = t;
    keys(T(l, "Scale"), [[t, [90, 90]], [t + 1.1, [190, 190]]], true); keys(T(l, "Opacity"), [[t, 0], [t + .15, k % 2 ? 40 : 60], [t + 1.1, 0]], true);
  }
}
function list(c, b) {
  var k, l, r, s, t, y;
  for (k = 0; k < b.list.length; k++) {
    t = .7 + k * .22; y = H * (.36 + k * .065);
    l = text(c, b.list[k], P.font_small, W * .058, LIGHT, "left", W * .07, y); l.inPoint = t; r = l.sourceRectAtTime(0, false);
    animator(l, [["ADBE Text Opacity", 0]], t, t + .15, false, false);
    s = shape(c, "strike", W * .06, y - W * .018); draw(s, "Rect", r.width + W * .04, 8, ACC, null, 0, 4); T(s, "Anchor Point").setValue([-(r.width + W * .04) / 2, 0]);
    T(s, "Rotate Z").setValue(-2.5); s.inPoint = t + .25; keys(T(s, "Scale"), [[t + .25, [0, 100]], [t + .38, [100, 100]]]);
  }
}
function dot(c, b, o) {          // the full stop grows and becomes the next background
  var x = o.L.x + o.rect.left + o.rect.width + o.L.px * .16, y = o.L.y - o.L.px * .08, l = shape(c, "brand dot", x, y), d = o.L.px * .2;
  draw(l, "Ellipse", d, d, ACC, null, 0, 0); l.inPoint = o.end - .1; z = 100 * H * 2.6 / d;
  keys(T(l, "Scale"), [[o.end - .1, [0, 0]], [o.end + .1, [100, 100]], [b.d - .25, [100, 100]], [b.d - .02, [z, z]]]);
}
function windowScene(c, b) {
  var bg = solid(c, DARK, "dark"), l = talk(c, b), m = l.property("ADBE Mask Parade").addProperty("ADBE Mask Atom").property("ADBE Mask Shape"), cx = W / 2, cy = H * .5, k, q, v, r, a, e;
  bg.moveToEnd();
  for (q = 0; q < 5; q++) { v = []; r = W * [.1, .3, .4, .425, .42][q]; for (k = 0; k < 9; k++) { a = k / 9 * 6.283 - q * .09; v.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } m.setValueAtTime([0, .1, .25, .45, b.d][q], poly(v)); }
  e = effect(l, "ADBE Gaussian Blur 2"); if (e) keys(e.property("ADBE Gaussian Blur 2-0001"), [[0, 70], [.35, 40], [.7, 0]]);
}
function phone(c, b) {
  var l = talk(c, b), e = effect(l, "ADBE Gaussian Blur 2"), k, n, x, d, t0 = .2, step, pw = W * .52, ph = H * .58;
  if (e) e.property("ADBE Gaussian Blur 2-0001").setValue(60);
  d = solid(c, DARK, "dim"); T(d, "Opacity").setValue(45);
  n = c.layers.addNull(); n.name = "phone (move me)"; n.threeDLayer = true; T(n, "Position").setValue([W / 2, H * .62, 0]); T(n, "Rotate Y").setValue(-16); T(n, "Rotate Z").setValue(2);
  function on(q, py) { q.threeDLayer = true; q.parent = n; T(q, "Position").setValue([0, py, 0]); return q; }
  x = shape(c, "phone body", 0, 0); draw(x, "Rect", pw, ph, DARK, [.2, .22, .2], 10, 90); on(x, 0);
  x = shape(c, "phone screen", 0, 0); draw(x, "Rect", pw * .86, ph * .5, [.14, .16, .14], null, 0, 24); on(x, -ph * .1);
  x = shape(c, "button", 0, 0); draw(x, "Rect", pw * .86, ph * .095, [.18, .2, .18], null, 0, 60); on(x, ph * .37);
  on(text(c, "New post", P.font_small, W * .04, LIGHT, "center", 0, 0), -ph * .4); on(text(c, "Post", P.font_small, W * .04, [.6, .6, .6], "center", 0, 0), ph * .38);
  step = Math.max(.12, (b.d - .7) / b.words.length);
  for (k = 0; k < b.words.length; k++) {
    x = on(text(c, b.words[k], P.font_big, W * .1, k === b.words.length - 1 ? ACC : LIGHT, "center", 0, 0), 0); d = t0 + k * step; x.inPoint = d;
    keys(T(x, "Position"), [[d, [0, ph * .08, 0]], [d + .12, [0, -ph * .07, 0]]]); keys(T(x, "Opacity"), [[d, 0], [d + .08, 100]], true);
    if (k < b.words.length - 1) x.outPoint = d + step;
  }
  keys(T(n, "Position"), [[0, [W / 2, H * 1.4, 0]], [.55, [W / 2, H * .62, 0]]]);
}
function cards(c, b) {
  solid(c, DARK, "dark");
  var n = c.layers.addNull(), k, x, p, cw = W * .46, gap = W * .5, step = b.d / b.cards.length, pos = [], col, t, y = H * .38; n.name = "slide";
  for (k = 0; k < b.cards.length; k++) {
    col = [ACC, PAPER, [.17, .19, .17]][k % 3]; p = b.cards[k].split("|");
    x = shape(c, "card " + (k + 1), 0, 0); draw(x, "Rect", cw, H * .37, col, null, 0, 18); x.parent = n; T(x, "Position").setValue([k * gap, 0]);
    for (t = 0; t < p.length; t++) {
      x = text(c, p[t], t ? P.font_small : P.font_big, W * (t ? .062 : .1), k % 3 === 1 ? (t ? ACC : DARK) : LIGHT, "left", 0, 0); x.parent = n;
      T(x, "Position").setValue([k * gap - cw * .42, H * .1 + t * W * .07]);
    }
    pos.push([k * step, [W * .36 - k * gap, y]]); if (k < b.cards.length - 1) pos.push([(k + 1) * step - .22, [W * .36 - k * gap, y]]);
  }
  keys(T(n, "Position"), pos);
}
var LOGO = media(B.logo);
function logo(c, b, first) {
  solid(c, PAPER, "paper"); var l, s, d = W * .07, o;
  if (LOGO) {
    l = c.layers.add(LOGO); s = 100 * Math.min(W * .62 / LOGO.width, H * .3 / LOGO.height); T(l, "Position").setValue([W / 2, H * (b.contact ? .36 : .45)]); T(l, "Scale").setValue([s, s]); l.motionBlur = true;
    if (!first) { keys(T(l, "Scale"), [[.15, [s * .7, s * .7]], [.55, [s, s]]]); keys(T(l, "Opacity"), [[.15, 0], [.35, 100]], true); }
  }
  if (b.after_dot) { l = shape(c, "brand dot", W / 2, H * .4); draw(l, "Ellipse", d, d, ACC, null, 0, 0); z = 100 * H * 2.6 / d; keys(T(l, "Scale"), [[0, [z, z]], [.3, [100, 100]], [.45, [0, 0]]]); }
  if (b.contact && B.contact) {
    text(c, "Contact us", P.font_small, W * .055, DARK, "center", W / 2, H * .69);
    o = { layer: text(c, B.contact, P.font_big, P.contact_px, DARK, "center", W / 2, H * .76), L: { x: W / 2, y: H * .76, px: P.contact_px } }; o.rect = o.layer.sourceRectAtTime(0, false); underline(c, o, .3);
  }
}
function extrude(c, b, o) {      // real depth: copies behind the word, all turning on one null
  var n = c.layers.addNull(), k, i, q; n.name = "turn"; n.threeDLayer = true; T(n, "Position").setValue([W / 2, H * .45, 0]);
  for (i = 0; i < o.length; i++) if (o[i].L.anim === "flip") {
    o[i].layer.threeDLayer = true;
    for (k = 1; k <= 7; k++) {
      q = o[i].layer.duplicate(); q.name = "depth"; q.moveAfter(o[i].layer); q.shy = true;
      var p = q.property("ADBE Text Properties").property("ADBE Text Document"), d = p.value; d.fillColor = [ACC[0] * .75, ACC[1] * .75, ACC[2] * .75]; p.setValue(d);
      T(q, "Position").setValue([o[i].L.x, o[i].L.y, k * 7]); q.parent = n;
    }
    o[i].layer.parent = n;
  }
  c.hideShyLayers = true; keys(T(n, "Rotate Y"), [[0, 32], [b.d, -26]], true);
}

// ---- scenes ----
var MAIN = comp(P.name, END, ROOT), b, c, o, s, bg;
for (i = 0; i < P.beats.length; i++) {
  b = P.beats[i]; s = b.scene; c = comp((i < 9 ? "0" : "") + (i + 1) + " " + s, b.d, SCENES); o = [];
  if (s === "talk") { talk(c, b); shade(c, b); }
  else if (s === "window") windowScene(c, b);
  else if (s === "phone") phone(c, b);
  else if (s === "cards") cards(c, b);
  else if (s === "logo") logo(c, b);
  else if (s === "broll") { bg = media(b.file); if (bg) { l = c.layers.add(bg); z = 100 * Math.max(W / bg.width, H / bg.height); keys(T(l, "Scale"), [[0, [z * 1.08, z * 1.08]], [b.d, [z, z]]], true); if (l.hasAudio) l.audioEnabled = false; } shade(c, b); }
  else {
    solid(c, s === "paper" ? PAPER : (s === "color" ? ACC : DARK), "background");
    if (s === "dark") { l = solid(c, [DARK[0] * 3, DARK[1] * 3, DARK[2] * 3], "glow"); mask(l, [[W * .3, H * .3], [W * .7, H * .3], [W * .7, H * .6], [W * .3, H * .6]], W * .6); }
    if (b.glyph) { l = text(c, b.glyph, P.font_big, W * 1.15, s === "paper" ? ACC : LIGHT, "center", W / 2, H * .42); keys(T(l, "Scale"), [[0, [70, 70]], [.4, [100, 100]]]); }
  }
  if (b.extra === "rings") rings(c, b);
  if (b.words && s === "talk") words(c, b);
  if (b.list) list(c, b);
  for (j = 0; b.lines && j < b.lines.length; j++) o.push(line(c, b.lines[j], b));
  if (b.underline && o.length) underline(c, o[o.length - 1], o[o.length - 1].end);
  if (b.extra === "dot" && o.length) dot(c, b, o[o.length - 1]);
  if (s === "dark") extrude(c, b, o);
  l = MAIN.layers.add(c); l.startTime = b.t; l.outPoint = b.t + b.d;
}
l = MAIN.layers.add(TALK); l.name = "VOICE"; l.enabled = false; l.moveToEnd();
if (P.music) { bg = media(P.music); if (bg) { l = MAIN.layers.add(bg); l.name = "MUSIC"; l.moveToEnd(); o = l.property("ADBE Audio Group").property("ADBE Audio Levels"); keys(o, [[0, [P.music_db, P.music_db]], [Math.max(0, END - 1.5), [P.music_db, P.music_db]], [END, [-48, -48]]], true); } }
for (i = 0; i < P.sfx.length; i++) {
  bg = media(P.sfx[i].file);
  if (bg) { l = MAIN.layers.add(bg); l.startTime = P.sfx[i].t; l.moveToEnd(); l.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([P.sfx[i].db, P.sfx[i].db]); }
}
MAIN.openInViewer(); app.endUndoGroup();
alert("personal-brand-edit: " + P.beats.length + " scenes built in '" + P.name + "'." + (missing.length ? "\nNOT FOUND: " + missing.join(", ") : "") + (notes.length ? "\nCheck: " + notes.join("; ") : ""));
})();
