#!/usr/bin/env python3
"""Measure talking footage before planning. It only reads the file; it never edits or renders video.

  check_footage.py talk.mp4 -o work [--music song.mp3] [--noise -34] [--gap 0.45]

Writes work/footage.json (size, fps, loudness, speech blocks to keep) and work/sheet_N.jpg (timed stills to look at).
Adds work/words.json (each word with its time) if faster-whisper and its model are available."""
import argparse, json, os, re, subprocess, sys
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("video"); p.add_argument("-o", "--out", default="work"); p.add_argument("--music")
p.add_argument("--noise", type=float, help="silence level in dB; default: 12 dB under the average level")
p.add_argument("--gap", type=float, default=.45, help="pauses longer than this are cut")
p.add_argument("--pad", type=float, default=.08); p.add_argument("--model", default="small"); p.add_argument("--lang")
a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
run = lambda *c: subprocess.run(c, capture_output=True, text=True)

def loud(f):
    e = run("ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    e = e[e.rfind("Summary:"):]
    g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(k + r":\s+(-?[\d.]+)", e))
    return {"lufs": g("I"), "range_lu": g("LRA"), "true_peak_db": g("Peak")}

r = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video)
if r.returncode: sys.exit("cannot read %s: %s" % (a.video, r.stderr.strip()))
j = json.loads(r.stdout); v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
if not v: sys.exit("no video in " + a.video)
snd = any(s["codec_type"] == "audio" for s in j["streams"])
n, d = map(int, v["avg_frame_rate"].split("/")); fps = n / d
w, h = v["width"], v["height"]
rot = next((abs(int(x.get("rotation", 0))) for x in v.get("side_data_list", []) if "rotation" in x), 0)
if rot in (90, 270): w, h = h, w
dur = float(j["format"]["duration"])
res = {"file": os.path.abspath(a.video), "width": w, "height": h, "fps": round(fps, 3), "duration": round(dur, 3), "notes": []}
if h < w: res["notes"].append("landscape: a 9:16 crop keeps only %d%% of the width" % (100 * h * 9 / 16 / w))
if min(w, h) < 1080: res["notes"].append("under 1080 px: punch-ins will look soft")
if v.get("color_transfer") in ("smpte2084", "arib-std-b67"): res["notes"].append("HDR footage: set colour management in the app, or it looks washed out")
if v["r_frame_rate"] != v["avg_frame_rate"]: res["notes"].append("frame rate may be variable (phone): sound can drift in Premiere and After Effects")
if snd:
    res["voice"] = loud(a.video)
    lv = a.noise if a.noise is not None else max(-50, (res["voice"]["lufs"] or -20) - 12)
    e = run("ffmpeg", "-hide_banner", "-i", a.video, "-vn", "-af", "silencedetect=noise=%.1fdB:d=%s" % (lv, a.gap), "-f", "null", "-").stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", e)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    en += [dur] * (len(st) - len(en)); keep, t = [], 0
    for s, x in zip(st, en):
        if s - t > .2: keep.append([max(0, t - a.pad), min(dur, s + a.pad)])
        t = x
    if dur - t > .2: keep.append([max(0, t - a.pad), dur])
    res["silence_level_db"] = round(lv, 1); res["cuts"] = [{"in": round(x, 3), "out": round(y, 3)} for x, y in keep]
    res["speech_seconds"] = round(sum(y - x for x, y in keep), 2)
else: res["notes"].append("no sound in this file")
if a.music: res["music"] = loud(a.music)
json.dump(res, open(os.path.join(a.out, "footage.json"), "w"), indent=1)
step = max(1, dur / 40)
run("ffmpeg", "-y", "-v", "error", "-i", a.video, "-vf",
    "fps=1/%f:start_time=0,scale=200:-2,drawtext=text='%%{pts\\:hms}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=5x4" % step,
    "-q:v", "3", os.path.join(a.out, "sheet_%d.jpg"))
if snd:
    try:
        from faster_whisper import WhisperModel
        seg, info = WhisperModel(a.model, compute_type="int8").transcribe(a.video, word_timestamps=True, language=a.lang)
        ws = [{"w": x.word.strip(), "t": round(x.start, 2), "e": round(x.end, 2)} for s in seg for x in s.words]
        json.dump({"language": info.language, "words": ws}, open(os.path.join(a.out, "words.json"), "w"), ensure_ascii=False, indent=0)
        print("words.json: %d words, language %s" % (len(ws), info.language))
    except Exception as x: print("no transcript (%s). Use the app's captions, or ask for the script." % type(x).__name__)
print(json.dumps(res, indent=1))
