# DaVinci Resolve

Notes from December 2026. Editions differ a lot, so be sure whether it is **free or Studio**: the title bar and Help > About say "DaVinci Resolve Studio" for the paid one.

| | Free | Studio |
|---|---|---|
| Claude connector | none built in | from 21.1: File > Setup AI Assistants |
| Python scripts | removed in 21.1 | yes |
| Lua | in the Console; the Scripts menu varies by build | yes |
| Fusion, Text+, Follower, 3D | yes | yes |
| Magic Mask, auto subtitles, some Resolve FX | no | yes |

Sources to recheck: Blackmagic's release notes for their version, blackmagicdesign.com/products/davinciresolve/compare. Don't work around a Studio limit; offer another look instead.

**Ways in.** Studio 21.1 or later: the built-in connector, set up by the user. Work on a copy of the project first. Free: computer use with the files below. Neither needs scripting.

## Steps

1. New project `<name>_v1`. **Before importing anything**, Project Settings > Master Settings: custom 1080x1920, frame rate as in the plan. The frame rate can't be changed later.
2. Install the fonts, then restart Resolve.
3. **Cut:** File > Import > Timeline, choose `NAME.xml`. This gives the speech cut with a named marker at each scene. If the clip is offline, right-click > Relink. If the import fails, make the cuts by hand from the cut sheet.
4. **Titles:** copy the `.setting` files from `titles/` into the folder below, restart Resolve, and find them in Edit page > Effects > Titles.
   - Windows: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\Titles\ContentEdit`
   - Mac: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/Edit/Titles/ContentEdit`

   If a title is missing from the list after the restart, check that the file is in that folder and ends in `.setting`, then restart again. Never edit a `.setting` file by hand beyond the text lines the script wrote. Drag each onto track V2 at the marker with its number and trim it to the scene length. Or paste a file's text into the node area of an empty Fusion Composition and connect the last Merge to MediaOut.
5. **Look at the first title before placing the rest.** If size or place is off, fix it there and make the same change in the others.
6. **Speaker:** cut V1 at each marker. Inspector > Zoom as in the cut sheet (118% means 1.18), and Dynamic Zoom or two keyframes for the slow push. Smooth the keys in the curve editor.
7. **Aperture, phone, cards, drifting words, dot, logo:** build in Fusion with the recipes below, one Fusion Composition per scene.
8. Grade on the Color page: one node for the balance, one for contrast and saturation, one soft window that lowers the background a little.
9. Fairlight: voice, music, effects on their own tracks. Export on the Deliver page.

## Fusion recipes

| Look | Nodes |
|---|---|
| Rise | Text+ with a Rectangle mask; right-click the text > Follower; key Offset (from below) and Opacity in the Modifiers tab; Timing > Between First and Last Character |
| Type | Text+ > Write On, key End 0 to 1; a thin accent Background as the cursor |
| Aperture | speaker > Polygon or nGon mask with 9 sides, key Size and Angle; Blur keyed to 0 |
| Phone | Rectangle masks with Corner Radius on Backgrounds, merged; then Image Plane 3D > Merge 3D > Camera 3D > Renderer 3D, Y rotation -16 |
| Hero with depth | Text 3D, Extrusion Depth about 0.1, accent on the bevel and sides, key Y rotation 32 to -26 |
| Drifting words | one Text+ each, Center driven by an expression with `sin(time/40+n)` and `cos(...)` |
| Dot to logo | Ellipse mask on an accent Background, key Width and Height past the frame, then down to the logo's dot |
| Hand thread | Tracker on the fingertip; connect its position to the dot |

Tamil: set the Follower to work by word where the version offers it, else fade the whole line up. Check vowel signs at full size.
Follower changes show only after a key is set, and spaces count as letters. Fonts may be listed as "Montserrat ExtraBold / Regular" or "Montserrat / ExtraBold", depending on the system; if a title falls back to another font, pick it in the Inspector.
