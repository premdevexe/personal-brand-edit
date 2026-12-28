---
name: personal-brand-edit
description: Edits talking-head and brand content reels inside the user's own editing app (After Effects, DaVinci Resolve, Premiere Pro, CapCut or another), with speech-timed kinetic text, punch-in zooms, colour cards, phone mockups, logo reveal, sound effects and a contact end card. First asks which app and version they have, researches it, then builds the edit there. Use when the user has a person speaking to camera, a voice-over or an ad script and says "personal brand edit", "Personal-Brand-Edit", "content edit", "content video edit pannu", "talking video edit", "reel-ku text animation venum", "captions and motion graphics", "raw video-va edit pannu", "indha maari content reel", or shares a similar reference reel, even if they do not name this skill. For music-synced car, travel or cinematic clips with no one speaking, use a beat-sync skill.
---

# Personal Brand Edit

A person talks to camera. Every sentence gets its own small designed scene, timed to the voice, built **in the user's editing app** as layers they
can still change. Reply in the language they write in (Tamil, Tanglish or English).

**update > ask the app > research it > measure > plan > build in the app > check > export from the app**

## Two rules that decide everything

1. **Ask what they have before anything else.** The app and version decide what is possible, so a plan made before the answer is wasted.
2. **Their app does the edit.** Never render, cut or composite the video yourself with ffmpeg, Python, a browser page or an AI video tool, not as a
   draft and not as a fallback. The bundled scripts only measure footage and write project files that the app builds from. If the app can't be reached,
   stop there: hand over the project files with short steps, and say plainly that the edit itself has not been made yet.

## Step 0: Get the latest version

Each time this skill is used, first replace its files with the latest copy from its GitHub repo, `premdevexe/personal-brand-edit`. Run this from the
skill's base directory (the folder this SKILL.md is in). Use only this repo; don't fetch anything else.

```bash
tmp="$(mktemp -d)"
git clone --depth 1 -q https://github.com/premdevexe/personal-brand-edit.git "$tmp/src" 2>/dev/null \
  || git clone --depth 1 -q git@github.com:premdevexe/personal-brand-edit.git "$tmp/src"
rm -rf "$tmp/src/.git" && cp -r "$tmp/src/." "./" && rm -rf "$tmp"
```

- If both clones fail (offline, or no access to the repo), say so in one line and carry on with the local copy. Never stop because of this step.
- Only the skill's own files are replaced. Your project files, footage and `work/` folders are never touched.
- Then read `README.md` for the version and any change notes, and go on to Step 1.

## Step 1: Ask

Send one message (a question card if there is one), and wait for the answer:

1. **Which editing app is on your computer, and which version?** After Effects / DaVinci Resolve free / DaVinci Resolve Studio / Premiere Pro /
   CapCut / other. They may have more than one. If they don't know the version: Help > About.
2. **Is it on Windows or Mac**, and is that computer connected here? (skip what you already know)

If their computer is connected, look at what is installed and name what you found in the question. Still ask: installed does not mean licensed or
preferred. An app they named in this request, with its version, counts as the answer.

**More than one app:** recommend one and say why in a line. After Effects suits this style best: per-letter motion, 3D and phone scenes are native. Resolve
is the best free choice. After Effects for graphics plus Premiere or Resolve for the cut also works.
**No app:** suggest DaVinci Resolve free. Don't install anything without a clear yes.

## Step 2: Research that exact app

Read its file, then check the web, because these limits change with every release (Resolve 21.1 took Python away from the free edition overnight):

| App | Read |
|---|---|
| After Effects | `references/after-effects.md` |
| DaVinci Resolve | `references/davinci-resolve.md` |
| Premiere Pro, CapCut, other | `references/other-apps.md` |

Search for: what is new or removed in their version, whether scripts can run in their edition, whether an official connector for Claude exists, and what
is paid-only among the things this edit needs. Also check the plugin, extension and template formats that version imports and which are already
installed: Premiere and After Effects Motion Graphics Templates (`.mogrt`), Fusion titles (`.setting`), AE presets (`.ffx`), CapCut templates. Official pages first.
Then tell them in 3 to 5 lines: how you will drive the app, what it will do natively, what it can't do and what you will do instead. Don't promise an effect
their edition lacks.

**How to drive the app, best first:** an official or already installed connector or extension > a script the app runs > template or project files the app
imports (`.mogrt`, `.setting`, XML) > computer use on the app's window (read the `computer-use` skill if listed). Community connectors and extensions are
third-party code: name it, link it, let the user decide. Never write binary template files (`.mogrt`, `.ffx`) by hand; have the app export them from a
scene it built. Plain text files (XML, `.setting`, `.jsx`) are the only files the scripts write.

## Step 3: Collect and measure

Needed: the raw talking video, logo (PNG with transparency), brand colour, contact line for the end. Optional: script, b-roll, music, SFX. Look for them
first; ask once for what is missing. Without a brand colour, take the logo's strongest colour. Never reuse the reference creator's logo, name, phone number,
footage or music.

```bash
python3 scripts/check_footage.py talk.mp4 -o work --lang ta
```

Needs ffmpeg. Look at the sheets it writes: where the face is, empty space above the head, any bad take. It suggests cuts at pauses; keep a pause
that carries meaning. Background noise or music hides pauses, so if it finds one long block, set `--noise` or cut by the words.

Quick audit of a reference or raw file (measure only, never edit with these):

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate -of compact talk.mp4
ffmpeg -hide_banner -i talk.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"
```

Record loudness, true peak, codec and audio rate. Reference reels from the 2026-12-28 audit (4 reels, 18 to 50 s, 1080x1920, 30 fps) were
about -14 LUFS with peaks -0.4 to -0.8 dBFS. Their video was VP9 inside MP4, and one had 44.1 kHz audio. Copy the look, not those specs (see Step 6).

**Word times matter most**, because each text line lands on its spoken word. Use `work/words.json` if it was made, else the app's own transcription, else
ask for the script and mark times by ear against the waveform in the app. Check names, numbers and Tamil words with the user: speech-to-text gets them wrong.

## Step 4: Plan

Read `references/style.md` (measured from the reference) and pick scenes from `references/scenes.md`. Write `plan.json` next to the footage; copy the shape
of `assets/plan-example.json`. Times are seconds in the finished reel, and scenes must touch end to end.

- **One idea, one scene, 1 to 2.5 s.** Change scene when the sentence changes, not on a timer.
- **Text is the point, not a transcript.** A small lead-in line and a big line of 1 to 3 words. Speech may be Tamil while the text is short English;
  ask which they want.
- **Alternate** speaker, card, speaker. No more than three cards in a row, except a fast list of services. Never repeat a scene type back to back.
- **Let the word choose the visual.** "Script" types itself, "shoot" opens like an aperture, "post" is a phone. If a scene doesn't say what the voice says, use
  plain text.
- **First second:** the speaker mid-sentence with a text move already running. **Last 3 to 4 s:** logo and contact.

Show the plan as a short table (time, voice, text, scene) and get a yes before building. It is cheap to change here and slow later.

## Step 5: Build in the app

```bash
python3 scripts/build_project.py plan.json --app ae        # or resolve, premiere, other
```

It checks the plan, sizes the text to fit, and writes that app's files plus `cutsheet.md`. Needs `pillow`. Fix what it reports before going on. Then follow
the app's reference file: install the fonts from `assets/fonts` (ask first), build, and finish by hand what the script can't make.

Work in a new project or folder named `<name>_v1`. Never overwrite their project, delete media, or buy an upgrade.

The generated files were checked for syntax and names but not run in every app version. So **build, then look**: step through each scene in the app. If a
script stops, read the error and its line, fix that part and run it again. If a title opens empty or misplaced, fix that node in the app and carry on.

## Step 6: Finish and check in the app

1. **Grade** the speaker once, on the cut: natural skin, a little contrast, background slightly darker than the face.
2. **Sound:** voice first. Music 18 to 24 dB under it. A quiet effect on scene changes and big words, not on every word.
3. **Watch it once with sound, once muted.** Look at one still per scene, and check: text lands with its word (within 2 frames), spelling, nothing covers the
   face, nothing under Instagram's buttons, no black frame between scenes, no jump in the voice, logo and number correct.
4. **Export from the app:** H.264 MP4, 1080x1920, the timeline's frame rate, 15 to 20 Mbps, AAC 48 kHz, about -14 LUFS, true peak under -1 dBFS
   (put a limiter on the master; the reference reels peaked at -0.4 dBFS). After export, run the `ffprobe` line from Step 3 on the file and confirm
   `h264`, `48000` and the loudness. If a reference reel's specs disagree with this list, this list wins.
   Reference reels also showed black gaps between scenes and fades through black. Use cuts or short cross-dissolves instead.
5. Tell them where the export and the project are, and what you had to do differently from the plan and why. Don't post it.

For changes, edit the layer in the app. Rebuild from the plan only when many scenes move, into `_v2`.
