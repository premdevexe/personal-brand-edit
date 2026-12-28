# After Effects

Best fit for this style. Notes from December 2026; check the user's version first.

## Ways in

1. **Connector.** At MAX 2026 Adobe announced that Claude and other assistants will be able to work inside After Effects and Premiere on the user's computer. Search whether it has shipped for
   their version, and look for After Effects tools in this session. Community connectors that run scripts also exist; let the user choose.
2. **Script by computer use or by the user:** Edit > Preferences > Scripting & Expressions (After Effects > Settings on Mac) > turn on "Allow Scripts to Write Files and Access Network" only if a script needs it (this
   one doesn't). Then File > Scripts > Run Script File.
3. **From a shell on their computer:** Windows `"C:\Program Files\Adobe\Adobe After Effects <year>\Support Files\AfterFX.exe" -r "C:\path\NAME.jsx"`; Mac `osascript -e 'tell application "Adobe After Effects <year>" to DoScriptFile "/path/NAME.jsx"'`.

## Steps

1. Install `assets/fonts` (with a yes), then restart After Effects. The script lists any font or file it couldn't find.
2. Put `NAME.jsx` in the same folder as `plan.json`, footage, logo and sounds: it finds files relative to itself.
3. Open a new project, run the script. It adds one folder "PERSONAL BRAND EDIT - NAME" and ends with a message. One undo removes it all.
4. What you get: **NAME** (the reel), **TALK (cut + grade here)**, and one comp per scene. Text, colours and keys are normal layers.
5. Open each scene comp and look at the middle and the last frame.
6. In TALK, select the GRADE layer and set Lumetri. Retime the cut there too.
7. Add the hand-built scenes from `scenes.md`.
8. File > Save As `<name>_v1.aep`.
9. Export: Composition > Add to Media Encoder Queue, H.264. Without Media Encoder: Render Queue, which has H.264 in version 23 and later.
10. **Only if the cut is in Premiere:** for each scene comp, mark its text as Essential Graphics properties, then File > Export > Motion Graphics Template, and install the `.mogrt` in Premiere as in `other-apps.md`. Check that the export exists in their version first.

## If something is off

| See | Do |
|---|---|
| Script stops at a line | Read the message, fix that call for this version, undo, run again |
| All letters appear at once | Animator > Range Selector > Advanced > Shape: Ramp Up; key Offset -100 to 100 |
| Tamil vowel signs separate | Same place > Based On: Words. Type panel menu > World-Ready composer |
| Text cut at the top or bottom | Enlarge the mask on that text layer |
| Sound drifts | Phone clip with variable frame rate: convert it to constant in Media Encoder, then Replace Footage |
| Two voices | Only the VOICE layer in the main comp should have sound on |
| Slow preview | Half resolution, turn motion blur off until the export |
