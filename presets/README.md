# Styles, tones and voices

The settings live in `presets.json`. See them all with `python kit.py catalogue --voices`.

## Styles

| Style | Best for | Look | Movement |
|---|---|---|---|
| `corporate` | everyday team material, processes, client updates | navy gradient, cards with a coloured top edge, title top left | cards rise into place, scenes slide sideways |
| `boardroom` | senior management, strategy, calm change messages | charcoal and gold, centred serif, numbered lines instead of cards, wide margins | slow fades, nothing slides |
| `newsroom` | monthly updates, results, announcements | white page, black masthead, condensed headlines, columns with rules, horizontal bars, captions in a black strip | text wipes in from the left, a red bar sweeps between scenes |
| `whiteboard` | explaining a concept, training | off-white board with a dot grid, handwriting, wobbly marker boxes, hatched charts | boxes sketch in, the board scrolls up between scenes |
| `playful` | reels, team events, training breaks | full-screen colour blocks that change each scene, heavy type, tilted stickers | stickers pop with a bounce, a circle opens the next scene |
| `future` | strategy, roadmaps, openings, innovation | indigo to violet with live light rays and a horizon grid, glowing outlines, items climbing in steps | items fly forward in depth, the camera zooms through each scene |
| `incident` | failures, risk, controls, lessons learned, monitoring | near-black control room, monospaced labels, status bar with a running clock, log rows, segmented bars | rows switch on like a console, a short glitch between scenes |

`"lights": false` in a storyboard gives `future` without rays, grid or glow. `"lights": true` adds rays to any other style.

Three older styles were too similar and now point to a neighbour: `client` to `corporate`, `serene` to `boardroom`, `scifi` to `incident`.

## Tones

| Tone | Good for |
|---|---|
| `calm` | definitions, reassurance |
| `warm` | openings, client advice |
| `neutral` | process steps, facts |
| `confident` | results, recommendations |
| `happy` | good news, team wins |
| `excited` | launches, growth moments |
| `serious` | risk, controls |
| `sad` | losses, lessons learned |
| `urgent` | deadlines, incidents, anger |
| `hushed` | closing line, suspense |

The voice engine controls intensity and pace, not a named emotion. The words do the rest.

## Voices

| Voice | |
|---|---|
| `me` | Your own voice |
| `af_heart` | American, female |
| `af_bella` | American, female |
| `af_nicole` | American, female |
| `af_sarah` | American, female |
| `am_michael` | American, male |
| `am_fenrir` | American, male |
| `am_puck` | American, male |
| `bf_emma` | British, female |
| `bm_george` | British, male |
| `bm_fable` | British, male |

## Your firm's own style

1. Copy the closest style in `presets.json` under a new name and change its `theme`: `bg1` and `bg2` (background, top and bottom), `ink` and `soft` (text), `accent` and `accent2` (the two sides of a story), `card` (boxes), `warn` (problems only).
2. In `engine/web/core.js`, add a line for it in `LOOKS` (copy the one it is based on).
3. In `engine/web/kit.css`, copy that style's block under the new name if boxes and charts should keep its shapes.
4. Fonts: put licensed `.woff2` files in `engine/fonts` and name them at the top of `kit.css`. If the brand is confidential, keep all of this out of the public repository.
5. Run `python kit.py catalogue` and check that text is easy to read on every background.
