# One Card Dungeon — agent tour

Start here. This file is the map; `design/README.md` is the field guide to
the art, and `image-replacement.md` is the authoritative plan/queue for the
card-art effort (if docs disagree, that file wins, then the per-area
READMEs under `design/`).

## What this project is

A browser implementation of the print-and-play board game *One Card
Dungeon* (by Barny Skinner; rules in `OCD_rules_ENG.pdf`/`.txt`). The
whole game plays on **one physical card**: a 5×5 dungeon grid with ability
boxes along the top and bottom edges, four monster figures in the corners
(one per difficulty tier), and coloured numerals on the tile edges. The
card is shown one side at a time; level bands flip/rotate it so the
opposing player reads their edge.

## The card-as-skin contract (read this before touching any art)

**Cards are designed so one can be dropped in as a skin for another.** The
game never draws the card in code — `#dungeon` in `main.css` is a CSS
background image, and a "skin" is simply a pair of face images that obey
the original card's geometry exactly. Concretely:

- A skin = **two 431×600 images**, A-side and B-side. The game shows one
  face at a time in a 432×472 box, cropped by `background-position`
  (`center -18px` shows the top band, `center -107px` the bottom band)
  and rotated 0° or 180°, chosen per level band in `main.css`
  (levels 1/5/9 and 3/7/11 use A; 2/6/10 and 4/8/12 use B, alternating
  rotation).
- `main.js` reads `?skin=` from the URL (`orig` → original webp art,
  `alt` → the first replacement PNGs, anything else → `delve`, the
  Sandy/Slate PNG faces, which is the default) and sets `data-skin` on
  `#dungeon`; CSS picks the background from that. Alt rules are the
  unqualified defaults; the `[data-skin='orig']` and
  `[data-skin='delve']` blocks (in that order) override them. **To add
  another skin:** add its two face files to `images/`, add a
  `[data-skin='<name>']` override block after the delve block, and
  extend the `skin` ternary in `main.js` `config()`.
- **Geometry is the contract.** A drop-in face must reproduce the
  original layout pixel-for-pixel in structure: 431×600 canvas, tile
  module **74×74** (grid 370×370 at origin (30,112)), ability boxes on
  both edges (the top row is the exact 180° reciprocal of the bottom),
  monster figures in the corner spots, hearts and level markers where
  the originals sit, numerals at tile upper-lefts (measured data in
  `design/dungeon/process/numerals/`). Within that geometry the art
  itself is free: successor monsters need not be the same creatures —
  what carries across is each tier's place in the difficulty ladder.
- **To ship a skin change:** put the faces at `images/{a,b}-side.png`
  (alt) or `images/{a,b}-side-delve.png` (delve) (keep the assembled
  masters in `design/dungeon/card/`; compose via
  `design/dungeon/card/RECIPE.md` + `build_card.py`), bump the `?v=`
  cache version on those URLs in `main.css`, then verify in the running
  game at several levels (bands + rotations) and under `?skin=delve`
  (default), `?skin=alt`, and `?skin=orig`. The originals
  (`images/a-side-orig.webp`, `b-side-orig.webp`) are canonical reference
  and are never overwritten.
- **Composition workflow (settled with the delve set, 2026-12-26):**
  HTML/CSS first, PNG second. Compose the face with
  `design/dungeon/card/build_card.py` (layout data:
  `GRIDS`/`POOLS`/`FACES`/`NUMERALS`), review it beside the original in
  a judging tab at equal scale, tune positions from measured in-frame
  rectangles, check rotation headroom in game coordinates, and only
  then render the approved HTML to a single 431×600 PNG per side and
  wire the skin. Full method, export command and pitfalls:
  `design/dungeon/card/RECIPE.md` — read it before composing a face.

## Code tour

- `index.html` — the page shell: `#dungeon`, occupants/dests lists,
  sceptre image, dice lists for abilities/energy, victory/defeat panels.
- `main.js` — UI glue only. Parses URL params (`level`, `seed`,
  `scenario`, `skin`, `options`, `monitor`, per-skill overrides), builds
  initial state via `ocd.js`, renders state into the DOM. Game rules do
  not live here.
- `ocd.js` — the game itself, pure state functions: `level()`, `hero()`,
  `monster(type, health, speed, attack, defense, range)`, movement,
  line-of-sight (`los`), `positions()`. The four monsters in tier order:
  spider (T1, HP2 Spd5 Atk4 Def4 Rng3), skeleton (T2, HP3 Spd4 Atk5 Def4
  Rng4), troll (T3, HP5 Spd3 Atk7 Def7 Rng2), dragon (T4, HP5 Spd5 Atk5
  Def5 Rng5). Dice faces and the sceptre are game images, not card art.
- `main.css` — all layout, the card-skin/crop/rotation rules above, and
  the dice sprite-sheet offsets (fixed geometry — replacement dice must
  match it or the CSS changes with them). Board font is Press Start 2P.
- `libs/` — the in-house functional library (`atomic_` is the copy
  `main.js` imports; `effects.js` dice rolling, `paths.js` grid paths).
- `tests/` — `scenarios.js` (named setups reachable via `?scenario=`)
  plus deno tests for pathfinding/LOS (`deno task test:pathfinding`,
  `test:los`). **Known pre-existing failures, not yours to chase unless
  asked:** `tests/los.js` imports an `H` export that `ocd.js` no longer
  provides, and one pathfinding test fails. Gameplay logic is out of
  scope for art work unless an image change forces a display-only fix.
- `specs/` — design notes for LOS/pathfinding. `media/` — README banner
  and sword art, not used by the game.

## The design folder (`design/`)

`design/README.md` explains what's what and how to use it — read it
before art work. The graphics were produced using the Hats (the
Visual Designer-led process in `image-replacement.md`). **Review
surfaces:** the first card set was reviewed on Tinka boards; the delve
set (new monsters, Sandy/Slate dungeon, card compositions) was reviewed
in **Pi Roam instead** — HTML widget tabs beside the transcript for
image judgement (text-free, original-vs-compose side by side at equal
scale), canvas boards for layout sketches (they hold strokes/text, not
images), markdown documents for live specs, and Files panes for the
actual PNGs. No Tinka install is needed for this work; boards/widgets
are built in and versioned by Roam. Shape, per area
(`monsters/`, `attributes/`, `dungeon/`):

- `originals/` — crops isolated from the original card sides, with source
  coordinates and stats in the area README. The muse: proportions are
  measured from these, art is authored fresh, never traced.
- `successors/` — the accepted replacement elements plus kept generator
  raws (`raw-*.png`). First-set mapping: Beholder (T1), Lizard Man (T2),
  Cave Troll (T3), Chimera (T4) in the `alt` skin. The `delve` (default)
  set: Drifting Jelly (T1), Goblin (T2), Owlbear (T3), Minotaur (T4) —
  see `monsters/four-more-spec.md` for stats/spec and
  `dungeon/competition/` for the Sandy/Slate tile competition (Ember
  filed; long-armed brute filed unused, all kept). Sunburst attribute
  icons are shared by both skins. `dungeon/card/` holds the assembled
  A/B masters, the generator (`build_card.py`) and `RECIPE.md`.
- `process/<job>/` — how each accepted element was made: `gen.py`
  (prompt, model `openai/gpt-image-2.6-sunburst`, reference images),
  `post.py` (deterministic alpha-trim / exact-size fit / ≤64-colour
  palette mapping; needs Pillow), `*-request.json`, `*-meta.json`
  (usage and **cost per call**), palette/post-result JSONs. Generation
  needs `OPENROUTER_API_KEY` in the environment — never stored in files.
  To remake an element: run its job's `gen.py`, then its `post.py`.

Working rules for art (Director rulings, details in `design/README.md`):

- Production art is **model-generated** (OpenRouter, prepaid credit, cost
  ceiling set by the Director — check the logged costs first). Agent
  Python hand-drawing is prototyping only and is **not kept**; there is
  no scratch folder anymore — anything key gets collected into `design/`.
- Transparent RGBA PNGs, judged on black; 16-bit retro pixel style;
  designed tiles carry **no numbers** (numerals are the settled Press
  Start 2P font layer). File names name the subject, never the tool —
  no model names in filenames.

## Running and verifying

- `deno task serve` (npx serve; a server is often already on :8080 —
  check with `lsof -i :8080`). Try `?level=2`, `?level=3`, `?skin=orig`.
- After any image/path change, rebuild/re-export as needed and verify in
  the browser at multiple level bands and both skins; bump `?v=` in
  `main.css` when game images change.

## Committing

- One bite at a time; checkpoint each successful bite with
  `save --agent -m "<subject>" -m "<details>"` (subject short; details =
  intent, what worked, pivots, constraints learned). `save` stages,
  commits, and pushes; branch `card-design` is allow-listed in `.saverc`.
  Git history is the rollback path — before destructive changes make
  sure the last checkpoint is clean. Present work as files in `design/`;
  `image-replacement.md` remains the authoritative queue/process record.
