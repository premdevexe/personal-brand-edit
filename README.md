# personal-brand-edit

A Claude skill for talking-head and brand content reels. Each sentence gets its own small designed scene, timed to the voice. The edit is built
**inside your own editing app** (After Effects, DaVinci Resolve, Premiere Pro, CapCut or another) as layers you can still change.

**Version:** 1.1.0

## What it does

1. Asks which editing app and version you have.
2. Checks what that version can do (scripts, templates, plugins, paid features).
3. Measures your footage (face position, pauses, word times).
4. Writes a `plan.json` scene plan and shows it for your yes.
5. Builds the project in your app and checks it scene by scene.
6. Exports from the app: H.264 MP4, 1080x1920, AAC, about -14 LUFS.

It never renders or cuts the video itself. The bundled scripts only measure footage and write project files that your app builds from.

## Use it

Ask Claude in a sentence, for example:

- "content video edit pannu" with your raw talking video
- "personal brand edit" with a logo, brand colour and contact line

Claude will ask which app you have first. Have ready:

- The raw talking video
- The logo as a PNG with a transparent background
- Your brand colour (or it takes the logo's strongest colour)
- The contact line for the end card

Optional: script, b-roll, music, sound effects.

## Auto-update

Every time the skill runs, Step 0 fetches the latest copy of this repo and replaces the skill's own files. Your footage and project files are never
touched. If there is no network or no access to the repo, the skill says so in one line and uses the copy it already has.

To update by hand, replace the skill folder with a fresh clone of this repo.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | The skill: the steps Claude follows |
| `references/after-effects.md` | Setup and build steps for After Effects |
| `references/davinci-resolve.md` | Setup and build steps for DaVinci Resolve (free and Studio) |
| `references/other-apps.md` | Premiere Pro (including the MOGRT route), CapCut and other apps |
| `references/scenes.md` | The scene types and when to use each |
| `references/style.md` | The look, measured from the reference reel |
| `scripts/check_footage.py` | Measures footage and finds pauses and word times (needs ffmpeg) |
| `scripts/build_project.py` | Turns `plan.json` into the app's files (needs `pillow`) |
| `scripts/ae_template.jsx` | After Effects script template |
| `assets/plan-example.json` | Example scene plan to copy from |
| `assets/fonts/` | Fonts for the edit (licences in `LICENSES.txt`) |

## Requirements

- Python 3, with `pillow` for `build_project.py`
- ffmpeg, for `check_footage.py`
- Git, for the auto-update step
- Your editing app, installed on your computer

## Changelog

- **1.1.0:** Motion Graphics Template (`.mogrt`) route for Premiere, template and plugin formats checked for each app, auto-update on every use, README.
- **1.0.0:** First version: After Effects, DaVinci Resolve, Premiere Pro, CapCut and other apps.
