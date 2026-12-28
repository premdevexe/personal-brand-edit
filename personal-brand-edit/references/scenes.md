# Scenes

Pick by what the voice says. "Script" = what `build_project.py` makes: **AE** full scene, **R** the Resolve title gives the text, shade and background only and the rest is built in
Fusion. Everything is in the cut sheet, for any app.

| Scene | Use when the voice... | Plan | Script |
|---|---|---|---|
| Speaker + text | talks to the viewer | `talk`, `place` top or bottom, `zoom` 1.0-1.2, `settle` for the opening | AE, R |
| Aperture | says shoot, focus, look | `window` | AE |
| Phone | says post, app, message, call, order | `phone` + `words` (last one is accent) | AE |
| Drifting words | lists doubts or options | `talk` + `words` | AE |
| Struck-out list | says "not this" | `talk` + `list` | AE |
| Rings | names the brand or goal | `talk` + `extra: rings` | AE |
| Brand dot | gives the answer | `talk` + `extra: dot`, next scene `logo` | AE |
| Underline | makes a promise | any + `underline: true` | AE, R |
| Paper card | is about writing, plans, price, terms | `paper` | AE, R |
| Colour card | names one service or offer | `color` + `glyph` (one letter or number) | AE, R |
| Sliding cards | shows a series: days, products, steps | `cards` + `cards: ["Big\|small"]` | AE |
| B-roll | mentions a place, product, process you have footage of | `broll` + `file` | AE; R text only |
| Dark hero card | says the main promise | `dark`, small line + up to 3 huge words | AE, R |
| Logo / end card | says the name; the end | `logo`, `contact: true` for the last | AE |

Line fields: `t` (seconds from the scene start), `text`, `size` small, big or huge, `anim` rise, type, blur or flip, `accent: true`.

## Build by hand (worth it once or twice per reel)

- **Edit window:** speaker shrinks to a rounded window at 50% height, a row of 8 small stills and a waveform under it, accent playhead in the centre. On the word "edit" move
  the right half of the strip and of the text 8% right, hold 0.8 s, close.
- **Hand thread:** track one fingertip (AE: Track Motion to a null; Resolve: Fusion Tracker). Put an accent dot with a white ring on it, and a 3 px curve from the text to the dot. Only if
  the hand stays in view.
- **Video into phone:** the speaker layer scales to 55% with rounded corners and a slight Y turn, a button fades in, a ring marks the tap, the button turns accent, dimmed copies slide out each side.
- **Grade wipe:** a grey, flat copy of the speaker over the graded one, wiped left to right by a thin white line in 0.4 s. For "editing", "before and after", "clean".
- **Vector letter:** outline of one letter draws on with its points, then fills from the bottom. For design.
- **Text behind the speaker:** needs a matte (AE Roto Brush, Resolve Studio Magic Mask, CapCut background removal). Check hair edges before using.

## Other businesses, same method

| Business | Swap in |
|---|---|
| Land and property | plot b-roll, a map pin as the brand dot, cards for location, size, approval, price |
| Clinic, school, coaching | cards for services, a struck-out list of worries, a calendar in the phone |
| Shop, food | product b-roll, price on a colour card, order screen in the phone |
| App or software | their real screen in the phone, sliding cards for features |

Prices, approvals and results on screen must come from the user. Never make up a number, a review or a badge.
