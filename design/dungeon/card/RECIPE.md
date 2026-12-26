# Card composition recipe (repeatable)

How a card face is composed from parts, so any future side/set can be built
the same way. The generator is `build_card.py` in this folder (restored from
git history and adapted 2026-12-26); it emits `card-a-v02.html` /
`card-b-v02.html`. **Workflow (settled 2026-12-26, the delve set):
HTML/CSS first for visual review, PNG second.** The HTML composition is
the judging artefact — the Director views it beside the original, tunes
placement/scale numerically, and only then is that exact layout rendered
to a single 431×600 PNG per side for the game.

## Geometry is the contract (measured from the originals)

- Face: **431×600**. Grid: 5×5 tiles of **74×74** at origin **(30,112)**.
- Ability boxes: 4 per edge, 68×70, bottom row x = 101/177/254/330 at
  y=502; the top row is the exact 180° reciprocal (x mirrored, y=28,
  contents rotated 180°). Upright reading order bottom L→R:
  speed, attack, defense, range.
- Monster figures sit in the measured corner boxes (top-right and
  bottom-left); the top figure is rendered rotated 180° (opposing player).
  Hearts sit at the **top-right of each monster spot** in that player's
  view: bottom heart upright at card (84,497) (Director-tuned left 10px
  from the original spot), top heart rotated 180° at its measured
  opponent spot (320,74).
- Flip convention (Director): "flip" = rotate the **whole card** 180°.
  Never simulate a flip by tweaking individual elements.

## Parts (all successor art, on black ground)

- **Tiles** per face from `POOLS` in `build_card.py`: A = Sandy competition
  floors 1–4 + Sandy stairs + Sandy wall (white top-down columns) at the
  cells where the original A stone-block pattern sat; B = Slate floors
  1–4 + Slate stairs + Slate wall (rubble) at the original B brick cells.
  Walls are the unpassable locations on both faces. Stairs sit at the
  measured corner cells. Floor variants are scattered with a fixed seed
  (`SEED`), avoiding orthogonally adjacent repeats, and never rotated
  (baked bevel shading stays on its authored edge: highlight top/left,
  shade bottom/right).
- **Attribute icons**: `design/attributes/successors/` (attack, defense,
  range-v2, speed, health), sized per `ICON_SIZE` in the generator.
- **Monsters**: the NEW ladder in the corner slots (`FACES` in the
  generator) — A: Drifting Jelly (top, rotated 180°) over Owlbear;
  B: Goblin (top, rotated 180°) over Minotaur. Ability nums, HP hearts
  and corner level markers follow the stat board
  (`design/monsters/four-more-spec.md`): jelly HP2 Spd5 Atk3 Def3 Rng2,
  goblin HP3 Spd4 Atk4 Def4 Rng3, owlbear HP5 Spd3 Atk6 Def6 Rng2,
  minotaur HP5 Spd2 Atk7 Def6 Rng2. Display boxes are the original
  figures' boxes, so placement stays pixel-true to the originals.

## Numerals (the embossed font layer — settled style)

- Font: **Press Start 2P**. Designed tiles carry no numbers; every numeral
  is this layer, positioned in `NUMERALS` / `FACES` data in the generator.
- **Tile spawn markers**: measured values/colours/insets from the
  originals (`../process/numerals/clusters-{a,b}.json`): TL markers upright
  at tile inset (8,8); BR markers are the opposing player's upper-left —
  inset from right/bottom, rendered rotated 180° with opponent-read values.
  Colours: red/pink/yellow (hero-read) and white/green/blue (opponent-read).
- **Corner level markers** next to each monster: exactly 3 per monster
  (Tier n reads n, n+4, n+8), coloured per stat; top markers rotated 180°.
- **Heart numerals**: white digit centred on the heart icon.
- **Emboss style** (`.tilenum` in the generator, keep verbatim):
  12px, slight dark backing `rgba(20,12,6,.20)`, soft drop shadow
  `1px 1px 5px rgba(0,0,0,.55)`, black outline via 8-way text-shadow
  `(±1,0)/(0,±1)/(±1,±1) #000`, plus a hard offset shadow
  `2px 2px 0 rgba(0,0,0,.45)`. Ability numerals share the white colour
  with the same outline treatment at 30px.

## To compose a new side/set

1. Add/choose the tile pool in `POOLS[face]` (finals must be exact 74×74).
2. Set `GRIDS[face]` kinds (`floor`/`stairs`/`wall`) — keep the measured
   stairs corners unless the Director rules otherwise.
3. Pick `SEED` (reshuffles floor scatter; stable otherwise).
4. Run `python3 build_card.py`; review in a judging tab (next section).
5. Tune layout data (`FACES` boxes/dx/dy/top, heart positions, `SEED`,
   pools) from measured in-frame rectangles, not eyeballing alone.
6. On approval, export PNGs (next sections), wire the skin, and verify
   in the running game at several level bands/rotations under
   `?skin=delve` (default), `?skin=alt`, and `?skin=orig`
   (per `AGENTS.md`). Originals in `images/*-orig.webp` are never
   overwritten.

## Reviewing in Pi Roam (instead of Tinka)

The delve set (2026-12-26) was reviewed in **Pi Roam**, not Tinka — no
per-project install, no local server of its own. Pi Roam provides, beside
the transcript: HTML widget tabs (the judging tabs), canvas boards
(sketch/layout only — board items are strokes/shapes/text, they cannot
embed PNGs), markdown documents (live spec beside the conversation),
Files panes (the actual PNGs in `design/`), and terminals. Widget
versions are kept by Roam (the bar steps v1→v2…; state persists across
versions), which is the versioning the Tinka boards used to give.

Judging-tab construction (learned the hard way):

- One widget tab per face: **original left, new compose right, no other
  text** (headings/captions interfere with layout judgement — the cards'
  own numerals are the only text).
- **Equal display scale is mandatory**: pin the original `<img>` and the
  compose to the same pixel size (we use 345×480: compose at `zoom:.8`,
  original `width:345px;height:480px`), tops aligned. A 5% mismatch
  (0.84 vs 0.80) reads as a layout error side by side.
- **Keep the font link**: extract the card's `<style>` *and* its
  `Press Start 2P` stylesheet `<link>` into the widget, or numerals
  silently fall back to a default face. Verify in-frame with
  `document.fonts.check('12px "Press Start 2P"')` and computed style.
- **Build widget HTML from parts in code** (generator HTML + per-image
  data URIs), never by reading a pre-embedded HTML file back — text
  reads truncate (~50KB) and silently amputate the card.
- Measure, don't guess: query element rects in the open frame
  (conversion: card coords = frame px / zoom) for monster/heart/box
  positions after every tuning change.

## Rotation headroom check (do this before export)

The game (`main.css`) shows the face in a 432×472 box: levels 1/5/9 and
2/6/10 crop `center -18px` and rotate the whole box 180°; levels 3/7/11
and 4/8/12 crop `center -107px` at 0°. So a top-corner monster in face
coordinates lands at the **bottom** edge of the visible band after
rotation — nearest the abilities/title overlay area. Direction trap:
the top monster is drawn upside-down in the face, so moving it *down*
in face coordinates moves it *up* on screen after rotation, toward
the overlay. To gain in-game headroom, move it **up** in the face
(jelly: top 29→19). Keep every figure's visible extent inside the
original figure's measured box (spider y44–94, troll y497–562, etc.)
unless the Director exceptions it (Minotaur fill). Re-verify visually
at levels 1–4 after export (below).

## Export: HTML → single PNG per side

Headless Chrome enforces a 500px minimum window width, so a
`--window-size=431,600` screenshot centre-crops the card and clips
corner monsters. Working method:

1. Screenshot on a 500×696 canvas (`--window-size=500,696`,
   `--hide-scrollbars`, `--force-device-scale-factor=1`,
   `--virtual-time-budget=8000` for fonts/images). The body is
   flex-centred horizontally only, so the card sits at x=34, y=0.
2. Crop `(34, 0)` to `(465, 600)` with Pillow → exact 431×600 PNG.
   Verify dimensions with `sips` and eyeball the corners (jelly/
   goblin top figures are the canaries for crop errors).
3. Save the master as `design/dungeon/card/card-{a,b}-v0N.png` and the
   game face as `images/{a,b}-side-<skin>.png`.

## Wiring a skin into the game

1. `main.css`: add the `[data-skin='<name>']` override block **after**
   the existing skin blocks (order matters — later rules win), one rule
   per level band (A: 1/5/9 + 3/7/11, B: 2/6/10 + 4/8/12), `?v=` bumped.
2. `main.js` `config()`: extend the `skin` selection chain; the
   fall-through branch is the default skin.
3. Verify live (`deno task serve`, often already on :8080): default
   (no param) plus `?skin=alt` and `?skin=orig`, at levels 1–4 at
   minimum — rotated and upright bands, dice alignment on the 74px
   grid, monster/hearts clear of overlays after rotation.
4. Update the skin contract in `AGENTS.md` (defaults, file names).
