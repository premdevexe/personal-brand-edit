#!/usr/bin/env python3
"""Turn plan.json into files that the user's own editing app builds from. This never renders or edits video.

  build_project.py plan.json --app ae        -> out/NAME.jsx          run inside After Effects
  build_project.py plan.json --app resolve   -> out/titles/*.setting  native Fusion titles, one per scene
                                                out/NAME.xml          the speech cut with scene markers
  build_project.py plan.json --app premiere  -> out/NAME.xml
  every run also writes out/cutsheet.md, which any app can be built from by hand (CapCut, VN, Filmora)."""
import argparse, json, os, re, sys
from urllib.parse import quote
from PIL import ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, "..", "assets", "fonts")
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("plan"); ap.add_argument("--app", required=True, choices=["ae", "resolve", "premiere", "other"]); ap.add_argument("-o", "--out", default="out")
a = ap.parse_args(); P = json.load(open(a.plan, encoding="utf-8")); root = os.path.dirname(os.path.abspath(a.plan))
W, H, FPS = P.setdefault("width", 1080), P.setdefault("height", 1920), P.setdefault("fps", 30)
B = P["brand"]; bad, warn = [], []
for k, v in dict(accent="#E05504", dark="#101511", light="#FDF9F0", paper="#FDFDF5", logo=None, contact=None).items(): B.setdefault(k, v)
for k in ("accent", "dark", "light", "paper"):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", B[k]): bad.append("brand.%s must look like #E05504" % k)
P.setdefault("face", [.5, .42]); P.setdefault("sfx", []); P.setdefault("music", None); P.setdefault("music_db", -22)
BIG, SMALL, TA = "Montserrat-ExtraBold", "Montserrat-SemiBold", "BalooThambi2-ExtraBold"
P.update(font_big=B.get("font_big", BIG), font_small=B.get("font_small", SMALL), tamil_font=B.get("font_tamil", TA))
tamil = lambda s: bool(re.search("[\u0B80-\u0BFF]", s))
def width(s, big=True):                       # text width when the font size is 1
    f = "BalooThambi2-ExtraBold-tamil" if tamil(s) else (BIG if big else SMALL)
    return ImageFont.truetype(os.path.join(FONTS, f + ".ttf"), 200).getlength(s) / 200

SCENES = "talk window phone cards logo broll paper color dark".split(); t = 0
for i, b in enumerate(P["beats"]):
    n = "beat %d" % (i + 1); s = b.get("scene")
    if s not in SCENES: bad.append("%s: scene must be one of %s" % (n, ", ".join(SCENES))); continue
    if abs(b["t"] - t) > .011: bad.append("%s starts at %s but the one before ends at %.2f" % (n, b["t"], t))
    t = b["t"] + b["d"]
    if s in ("phone",) and not b.get("words"): bad.append(n + ": phone needs words")
    if s == "cards" and not b.get("cards"): bad.append(n + ": cards needs cards")
    if s == "broll" and not b.get("file"): bad.append(n + ": broll needs file")
    if b["d"] < .6: warn.append("%s is %.2fs, too short to read" % (n, b["d"]))
    if b["d"] > 3.2 and s not in ("logo",): warn.append("%s holds %.1fs; the reference changes something every 1-2.5s" % (n, b["d"]))
    place = b.setdefault("place", {"paper": "card", "color": "card", "cards": "card", "dark": "stack", "broll": "card"}.get(s, "top"))
    L = b.setdefault("lines", [])
    if len(L) > (4 if s == "dark" else 3): warn.append(n + ": more than 3 lines of text")
    left = place == "card"; x = W * .085 if left else W / 2
    for l in L:
        l.setdefault("t", .1); l.setdefault("size", "big"); big = l["size"] != "small"
        if l["t"] >= b["d"]: bad.append("%s: '%s' starts after the scene ends" % (n, l["text"]))
        if tamil(l["text"]):
            l["font"] = P["tamil_font"]; l["words"] = True
            if re.search("[A-Za-z]", l["text"]): warn.append("%s: '%s' mixes Tamil and English; put them on separate lines, one font covers only one" % (n, l["text"]))
        else: l["font"] = P["font_big"] if big else P["font_small"]
        cap = {"small": .072, "big": .145, "huge": .3 if place == "stack" else .21}[l["size"]]
        l["px"] = round(min(cap, .83 / max(.01, width(l["text"], big))) * W, 1)
        if place == "stack" and big: l.setdefault("anim", "flip")
    same = [l["px"] for l in L if l["size"] == "big"]
    for l in L:
        if l["size"] == "big": l["px"] = min(same)
        if l["px"] < W * .04: warn.append("%s: '%s' is too long for one line" % (n, l["text"]))
    y = H * {"top": .135, "bottom": .70, "card": .70, "stack": .22}[place]; prev = None
    for l in L:
        if prev: y += (prev["px"] + l["px"]) / 2 * (1.18 if prev["size"] == "small" else .98)
        l.update(cy=round(y, 1), y=round(y + l["px"] * .35, 1), x=x, just="left" if left else "center"); prev = l
    if prev and prev["cy"] > H * .84: warn.append(n + ": text goes under Instagram's buttons and caption")
    if b.get("extra") == "rings" and L: L[-1]["wave"] = True
    b["exit"] = i + 1 < len(P["beats"])
    b["after_dot"] = i > 0 and P["beats"][i - 1].get("extra") == "dot"
P["contact_px"] = round(min(.12, .83 / width(B["contact"])) * W, 1) if B["contact"] else 0
speech = sum(c["out"] - c["in"] for c in P["cuts"])
if any(c["out"] <= c["in"] for c in P["cuts"]): bad.append("a cut has out before in")
seen = max([b["t"] + b["d"] for b in P["beats"] if b["scene"] in ("talk", "window", "phone")] or [0])
if seen > speech + .05: bad.append("the speaker is on screen until %.2fs but the cuts hold only %.2fs" % (seen, speech))
if t + .05 < speech: bad.append("the scenes end at %.2fs and cut off the voice, which ends at %.2fs" % (t, speech))
for s in P["sfx"]: s.setdefault("db", -12)
for f in [P["footage"], P["music"], B["logo"]] + [s["file"] for s in P["sfx"]] + [b.get("file") for b in P["beats"]]:
    if f and not os.path.exists(f if os.path.isabs(f) else os.path.join(root, f)): warn.append("file not here: " + f)
for m in warn: print("note:", m)
if bad: sys.exit("fix the plan first:\n- " + "\n- ".join(bad))
os.makedirs(a.out, exist_ok=True); save = lambda n, s: (open(os.path.join(a.out, n), "w", encoding="utf-8").write(s), print("wrote", os.path.join(a.out, n)))

# ---------- After Effects ----------
if a.app == "ae":
    save(P["name"] + ".jsx", open(os.path.join(HERE, "ae_template.jsx"), encoding="utf-8").read().replace("/*PLAN*/null", json.dumps(P, indent=1)))

# ---------- speech cut as FCP7 XML: opens in Resolve (free too) and Premiere ----------
def xml():
    src_fps = P.get("footage_fps", FPS); tb = round(FPS); ntsc = "TRUE" if abs(FPS - tb) > .005 else "FALSE"
    stb = round(src_fps); sn = "TRUE" if abs(src_fps - stb) > .005 else "FALSE"
    rate = "<rate><timebase>%d</timebase><ntsc>%s</ntsc></rate>" % (tb, ntsc); srate = "<rate><timebase>%d</timebase><ntsc>%s</ntsc></rate>" % (stb, sn)
    fw, fh = P.get("footage_size", [W, H]); esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
    path = P["footage"] if os.path.isabs(P["footage"]) or re.match("[A-Za-z]:", P["footage"]) else os.path.join(root, P["footage"])
    url = "file://localhost/" + quote(path.replace("\\", "/").lstrip("/"), safe="/:"); last = max(c["out"] for c in P["cuts"])
    ff = '<file id="f1"><name>%s</name><pathurl>%s</pathurl>%s<duration>%d</duration><media><video><samplecharacteristics>%s<width>%d</width><height>%d</height></samplecharacteristics></video><audio><channelcount>2</channelcount></audio></media></file>' % (
        esc(os.path.basename(path)), url, srate, round(last * src_fps) + 1, srate, fw, fh)
    V, A, at = [], [], 0
    for i, c in enumerate(P["cuts"]):
        s = round(at * FPS); at += c["out"] - c["in"]; e = round(at * FPS); inn = round(c["in"] * FPS)
        body = '<name>%s</name><duration>%d</duration>%s<start>%d</start><end>%d</end><in>%d</in><out>%d</out>' % (esc(os.path.basename(path)), round(last * FPS) + 1, rate, s, e, inn, inn + e - s)
        links = "".join('<link><linkclipref>%s%d</linkclipref><mediatype>%s</mediatype><trackindex>1</trackindex><clipindex>%d</clipindex></link>' % (k, i, m, i + 1) for k, m in (("v", "video"), ("a", "audio")))
        V.append('<clipitem id="v%d">%s%s%s</clipitem>' % (i, body, ff if i == 0 else '<file id="f1"/>', links))
        A.append('<clipitem id="a%d">%s<file id="f1"/><sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>%s</clipitem>' % (i, body, links))
    mk = "".join("<marker><name>%02d %s</name><comment>%s</comment><in>%d</in><out>-1</out></marker>" % (i + 1, b["scene"], esc(" / ".join(l["text"] for l in b["lines"])), round(b["t"] * FPS)) for i, b in enumerate(P["beats"]))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="5"><sequence id="s1"><name>%s</name><duration>%d</duration>%s<media><video><format><samplecharacteristics>%s<width>%d</width><height>%d</height>'
            '<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format><track>%s</track></video><audio><track>%s</track></audio></media>%s</sequence></xmeml>\n') % (esc(P["name"]), round(t * FPS), rate, rate, W, H, "".join(V), "".join(A), mk)
if a.app in ("resolve", "premiere"): save(P["name"] + ".xml", xml())

# ---------- Fusion titles ----------
def fusion(i, b):
    f = lambda s: round(s * FPS); q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'; end = f(b["d"]); T, x = [], [0]
    def node(name, typ, body, vis=True):
        x[0] += 1; T.append("%s = %s { Inputs = { %s }%s }" % (name, typ, body, ", ViewInfo = OperatorInfo { Pos = { %d, %d } }" % (x[0] % 8 * 110, x[0] // 8 * 60) if vis else ""))
    V = lambda k, v: "%s = Input { Value = %s }, " % (k, v); R = lambda k, op, s: '%s = Input { SourceOp = "%s", Source = "%s" }, ' % (k, op, s)
    size = V("GlobalOut", end) + V("Width", W) + V("Height", H)
    def spline(name, ks):                      # eased keys: flat handles a third of the way
        o = []
        for n, (k, v) in enumerate(ks):
            h = ""
            if n: h += ", LH = { %.4f, %s }" % (k - (k - ks[n - 1][0]) / 3, v)
            if n + 1 < len(ks): h += ", RH = { %.4f, %s }" % (k + (ks[n + 1][0] - k) / 3, v)
            o.append("[%s] = { %s%s }" % (k, v, h))
        T.append("%s = BezierSpline { KeyFrames = { %s } }" % (name, ", ".join(o)))
    col = lambda h, al=1: "".join(V("TopLeft" + n, "%.4f" % v) for n, v in zip(("Red", "Green", "Blue", "Alpha"), [int(h[k:k + 2], 16) / 255 * al for k in (1, 3, 5)] + [al]))
    def bg(name, h, al=1, m=None): node(name, "Background", size + col(h, al) + (R("EffectMask", m, "Mask") if m else ""))
    def rect(name, cx, cy, w, h, extra="", soft=0): node(name, "RectangleMask", V("MaskWidth", W) + V("MaskHeight", H) + V("Center", "{ %.5f, %.5f }" % (cx / W, 1 - cy / H)) + ("" if "Width =" in extra else V("Width", "%.5f" % (w / W))) + V("Height", "%.5f" % (h / H)) + V("SoftEdge", soft) + extra)
    solid = {"paper": B["paper"], "color": B["accent"], "dark": B["dark"], "cards": B["dark"], "window": None, "logo": B["paper"]}.get(b["scene"])
    bg("Base", solid or B["dark"], 1 if solid else 0); last = "Base"
    def over(name):
        nonlocal last; m = "Merge%d" % sum(" = Merge {" in s for s in T); node(m, "Merge", R("Background", last, "Output") + R("Foreground", name, "Output") + V("PerformDepthMerge", 0)); last = m
    if not solid and b["lines"]:
        top = b["place"] == "top"; rect("ShadeMask", W / 2, H * (0 if top else 1), W * 2, H * .36, soft=.12); bg("Shade", B["dark"], .78, "ShadeMask"); over("Shade")
    for n, l in enumerate(b["lines"]):
        k0, N, s = f(l["t"]), "L%d" % (n + 1), l["px"]; w = width(l["text"], l["size"] != "small") * s; cx = l["x"] + w / 2 if l["just"] == "left" else l["x"]
        fam, sty = (l["font"].split("-") + ["Regular"])[:2]; fam = {"BalooThambi2": "Baloo Thambi 2"}.get(fam, fam)
        kind = l.get("anim", "rise"); dur = max(3, f(.32 if kind != "type" else .03)); rect(N + "Clip", cx, l["cy"] - s * .06, w + s * 1.5, s * 1.36)
        color = B["accent"] if l.get("accent") else B["dark"] if b["scene"] == "paper" else B["light"]
        node(N, "TextPlus", size + V("Font", q(fam)) + V("Style", q(sty)) + V("Size", "%.5f" % (s / W)) + "".join(V(c + "1", "%.4f" % (int(color[k:k + 2], 16) / 255)) for c, k in (("Red", 1), ("Green", 3), ("Blue", 5)))
             + V("Center", "{ %.5f, %.5f }" % (l["x"] / W, 1 - l["cy"] / H)) + V("VerticalJustificationNew", 3) + V("HorizontalJustificationNew", 3) + V("HorizontalLeftCenterRight", -1 if l["just"] == "left" else 0)
             + V("MotionBlur", 1) + V("Quality", 4) + R("StyledText", N + "Follow", "StyledText") + (R("EffectMask", N + "Clip", "Mask") if kind in ("rise", "flip") else ""))
        per = max(1, f(min(.6, .22 + .025 * len(l["text"])) - .3)) if kind != "type" else f(.055 * len(l["text"]))
        move = {"rise": (0, -1.3 * s / W), "flip": (0, -1.3 * s / W), "blur": (.4 * s / W, 0)}.get(kind)
        node(N + "Follow", "StyledTextFollower", "Order = Input { Value = 7 }, DelayType = Input { Value = 2 }, " + V("Delay", per) + "Text = Input { Value = StyledText { Value = %s } }, " % q(l["text"])
             + (R("CharacterOffset", N + "Path", "Position") if move else "") + R("Opacity1", N + "Fade", "Value")
             + (V("Softness1", 1) + R("SoftnessX1", N + "Blur", "Value") if kind == "blur" else ""), False)
        spline(N + "Fade", [(k0, 0), (k0 + max(1, dur // 2), 1)])
        if move:
            T.append('%sPath = PolyPath { DrawMode = "InsertAndModify", Inputs = { Displacement = Input { SourceOp = "%sMove", Source = "Value" }, PolyLine = Input { Value = Polyline { Points = { { Linear = true, LockY = true, X = %.5f, Y = %.5f }, { Linear = true, LockY = true, X = -0.5, Y = -0.5 } } } } } }' % (N, N, -.5 + move[0], -.5 + move[1]))
            spline(N + "Move", [(k0, 0), (k0 + dur, 1)])
        if kind == "blur": spline(N + "Blur", [(k0, 12), (k0 + dur, 0)])
        over(N)
    if b.get("underline") and b["lines"]:
        k = f(l["t"] + .45); rect("LineMask", cx, l["cy"] + s * .71, w, 7, R("Width", "LineGrow", "Value")); spline("LineGrow", [(k, 0), (k + f(.3), round(w / W, 5))]); bg("Line", B["accent"], 1, "LineMask"); over("Line")
    name = "CE%02d_%s" % (i + 1, b["scene"]); ind = ",\n    ".join(T)
    return name, '{\n Tools = ordered() {\n  %s = MacroOperator {\n   Inputs = ordered() { },\n   Outputs = { MainOutput1 = InstanceOutput { SourceOp = "%s", Source = "Output" } },\n   ViewInfo = GroupInfo { Pos = { 0, 0 } },\n   Tools = ordered() {\n    %s\n   }\n  }\n },\n ActiveTool = "%s"\n}\n' % (name, last, ind, name)
if a.app == "resolve":
    os.makedirs(os.path.join(a.out, "titles"), exist_ok=True)
    for i, b in enumerate(P["beats"]):
        if b["lines"]: n, s = fusion(i, b); save("titles/%s.setting" % n, s)

# ---------- cut sheet ----------
tc = lambda s: "%02d:%05.2f" % (s // 60, s % 60); o = ["# %s: cut sheet" % P["name"], "", "%dx%d, %s fps, %.2f s. Accent %s, dark %s, light %s. Fonts: %s, %s." % (W, H, FPS, t, B["accent"], B["dark"], B["light"], P["font_big"], P["font_small"]), "", "## Speech cuts", "", "| # | Source in | Source out | Lands at |", "|---|---|---|---|"]; at = 0
for i, c in enumerate(P["cuts"]): o.append("| %d | %s | %s | %s |" % (i + 1, tc(c["in"]), tc(c["out"]), tc(at))); at += c["out"] - c["in"]
o += ["", "## Scenes", "", "| # | Time | Scene | Speaker size | Text (time, px size, centre from top, move) | Extra |", "|---|---|---|---|---|---|"]
for i, b in enumerate(P["beats"]):
    ex = [str(b[k]) if not isinstance(b[k], list) else "%s: %s" % (k, ", ".join(b[k])) for k in ("extra", "list", "words", "cards", "glyph", "file") if b.get(k)] + (["underline"] if b.get("underline") else [])
    o.append("| %d | %s-%s | %s | %d%% | %s | %s |" % (i + 1, tc(b["t"]), tc(b["t"] + b["d"]), b["scene"], 100 * b.get("zoom", 1), "<br>".join("%s **%s** %dpx, y %d%%, %s" % (tc(b["t"] + l["t"]), l["text"], l["px"], 100 * l["cy"] / H, l.get("anim", "rise")) for l in b["lines"]), "; ".join(ex).replace("|", " ")))
o += ["", "## Sound", ""] + ["- %s %s at %s dB" % (tc(s["t"]), s["file"], s["db"]) for s in P["sfx"]] + ["- Music: %s at %s dB" % (P["music"], P["music_db"])]
save("cutsheet.md", "\n".join(o) + "\n")
