# Premiere Pro, CapCut and others

Notes from December 2026. Check the user's version and plan.

## Premiere Pro

- Look for the official Adobe connector first (announced at MAX 2026 for Premiere and After Effects). Community ones exist; let the user choose.
- `build_project.py plan.json --app premiere` writes `NAME.xml`: File > Import. It holds the speech cut and scene markers.
- Per-letter motion is weak in Premiere. If they also have After Effects, build the scenes there (`after-effects.md`) and bring them in as Motion Graphics Templates (`.mogrt`) or with File > Adobe Dynamic Link > Import After Effects Composition.
- **MOGRT route (AE to Premiere):** after AE builds a scene, export it from AE as a Motion Graphics Template (File > Export > Motion Graphics Template), then in Premiere open the Essential Graphics panel and install or drag the `.mogrt` onto the timeline at its marker. Only text set as Essential Graphics properties in AE shows up as editable in Premiere. Check that this export exists in their AE version first.
- Installed `.mogrt` templates the user already owns: list them in the Essential Graphics panel before building anything new, and reuse one if it does the job.
- Premiere alone: one Essential Graphics text layer per line, moving from +100% of its height to 0 inside a mask in 8-10 frames, ease out. Line by line instead of letter by letter: say so. Transform effect with shutter angle 180 gives motion blur.
- Transcription is built in (Window > Text) and gives word times.

## CapCut

- No scripting, so use computer use on the desktop app, or give the user the cut sheet. Work from `cutsheet.md`: sizes and positions are in pixels on 1080x1920.
- Free and Pro lines move often. Auto captions and many effects are marked Pro. Before building, look for the Pro badge on each thing the plan needs. Never start a trial or subscription.
- Rise: text > Animation > In, choose an upward letter-by-letter one, 0.4 s. Type: Typewriter. Fonts installed on the computer appear in the font list after a restart.
- Shade: a black-to-clear PNG or a feathered mask on a dark clip. Punch-in: scale 118% with the anchor on the face. Phone: a frame overlay with the video under it and a mask.
- Tamil: avoid letter animations; use a word or line one.
- Compound clip per scene keeps the timeline readable.

## Any other app (VN, Filmora, Final Cut, Alight Motion)

Find out in its help pages: 9:16 at the plan's frame rate, keyframes with easing, per-letter text animation, masks, custom fonts, XML import. Then build from the cut sheet in this order: speech cut, speaker zooms, text, cards, sound.
Final Cut Pro can't open this XML without a converter; make the cuts by hand.

Drop what the app can't do rather than faking it badly. Clean cuts, two text sizes, one accent colour and text on the exact word already give most of this look.
