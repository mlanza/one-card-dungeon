# Successor elements (authored fresh, originals are the muse)

## Monsters
- `monsters/lizardman-profile-v01.png` was Candidate E, the hand-drawn
  reference used to generate the winner; removed with the other options.
- **Accepted: Lizard Man, Tier 2 (AI Sunburst).** Generated via OpenRouter
  (`openai/gpt-image-2.6-sunburst`, $0.032) from Candidate E + troll/dragon
  references, transparent PNG, post-processed to 56x62 sprite spec.
  Raw and final sprite: `monsters/gen-trials/raw-gpt-image-2.6-sunburst.png`,
  `monsters/gen-trials/gpt-image-2.6-sunburst-sprite.png`; board wrapper:
  `monsters/html/gpt-image-2.6-sunburst-sprite.html` (transparent sprite on
  black, as monsters appear on black).
- All other candidate options (hand-drawn lizard variants, crab, wasp,
  mushroom imp, Nano Banana take) were removed at the Director's direction
  as subpar — board items deleted and files discarded. The Sunburst raw
  is kept as provenance.

## Rules for successors
- Transparent PNG (RGBA) always; monsters designed and judged on black.
- 16-bit retro pixel style, slight profile staging, no numbers on tiles.
- Cohesion process: frozen style tokens, same canonical references every
  generation, deterministic post-processing (alpha, exact size, palette),
  Director acceptance. Future batches should cluster palette tighter
  (~32-48 colours; trial sprite used 211 mapped from references).
- Agent Python hand-drawing is prototyping only (Director ruling) — not
  production quality. Production route is OpenRouter prepaid-credit
  generation (no subscription), ceiling set by the Director.
- `monsters/gen-trials/chimera-sunburst-sprite.png` — **Chimera, Tier 4**
  (the big monster; Director-directed). Sunburst via OpenRouter ($0.039),
  references: accepted lizard man + dragon + troll. Transparent PNG
  requested and verified; post-processed to 72x60, <=64 colours. Placed
  variant includes sprite-derived flame colours so the breath reads hot
  (literal references-only palette version kept as
  `chimera-sunburst-sprite-refpalette.png`; raw kept alongside).
- `monsters/gen-trials/beholder-sunburst-sprite.png` — **Beholder, Tier 1**.
  Sunburst via OpenRouter ($0.045), references: accepted lizard man +
  chimera + spider (Tier 1 muse). Small young beholder, three-quarter
  profile, gold eye-ray spark (ranged), transparent PNG verified,
  56x62, 41 colours (glow colours reserved in palette). Raw kept in
  gen-trials/. Board wrapper: `monsters/html/beholder-sunburst-sprite.html`.
- `monsters/gen-trials/cavetroll-sunburst-sprite.png` — **Cave Troll,
  Tier 3**. Sunburst via OpenRouter (visible subagent cave-troll-gen),
  references: lizard + chimera + beholder anchors + troll muse.
  Frame-filling hunched brute (Director brief: too big for the spot),
  transparent PNG, 64x64 sprite spec. Raw kept in gen-trials/.

- `monsters/gen-trials/tiles/*-sunburst.png` — five successor tiles
  (plain-a, stone-block, stairs, plain-b, brick-wall), Sunburst via
  OpenRouter ($0.22 total), each post-processed to exact 74x74 on a
  shared <=64-colour palette, no numbers. Stone-block inset came out
  smaller than the original's — flagged for iteration. Raws kept in
  the same folder. Sunburst is the Director-noted preferred model
  (pleased with outputs); see image-replacement.md management section.
- `monsters/gen-trials/tiles2/*-sunburst.png` — **tile set 2** (Director:
  set 1 was too clone-like): spiral-stairs overlay (fully transparent, sits on a floor
  tile), boulder-wall (single squarish cracked boulder, rounded corners).
  (Cobblestone floor was rejected/removed at Director direction; floors
  use the set-1 tiles similar to the originals.)
  Greyish palette, exact 74x74, no numbers. Placed as a second candidate
  row on the Dungeon tiles board; set 1 kept above them.
- `tiles/shadows/{edge,corner,short}-shadow.png` — transparent 74x74
  cast-shadow overlays matching the originals' halftone wall shadows,
  laid directly on floor tiles. Canonical orientation is the bottom
  edge (corner: bottom+right; short: bottom-left half tapering out);
  rotate/flip in-engine as needed. Generated procedurally by
  `make_shadows.py` (measured dot geometry), demo composite included.
- Range bow v2 (`attrs/range-sunburst-v2.png`): corrected take — undrawn
  at rest with straight string, diagonal orientation matching the
  original bow (previous Sunburst bow was pulled/upright, rejected but
  kept in folder).
- `tiles/plain-a-flat-sunburst.png` (in gen-trials/tiles/) — flat base
  plain tile: Sunburst-generated with even lighting, NO baked shading
  (band check: bottom darkness 115 vs mid 117). Layer test on Dungeon
  board compares: flat alone / shadow asset alone / flat+asset composite /
  flat+CSS gradient shadow / flat+CSS halftone dots.
- Session resume 2026-12-25: prior pile saved as checkpoint `9a6a69d`
  (pushed). Owed [[Hat/Visual Designer]] note posted (Python hand-drawing
  = prototyping only; Sunburst preferred). `nt post` is broken in this
  install — `post.ps1` pipes through a missing `nt blocks` command;
  workaround: `... | nt parse | deno run --allow-all nt.d/note.js update <page>`.
- Layer-test ruling (Director, 2026-12-25): CSS gradient shading does not
  work; CSS halftone dots do. Six dot variants added on the Dungeon board
  (`tiles/html/layer-dots-{fine,med,coarse}-{dense,sparse}.html`): pitch
  14/26/40px in the 1000px test wrap (~1/2/3px at 74px tile scale), dot
  radius 30% (dense) vs 17% (sparse) of pitch, alpha .62, same 42% fade
  mask.
- Dot ruling (Director, 2026-12-25): medium/dense is the best CSS
  technique — keep only that one. Gradient rejected; fine/coarse and
  sparse variants pruned (board items deleted, HTML files removed).
  A both-on-the-map trial (flat floors + dots vs composite) was then
  made and REJECTED by the Director ('CSS is definitely out') and
  fully undone: cards restored to the previous composite assembly
  (shaded successor tiles + asset cast shadows), flat v2/v3 deleted.
- Card numerals corrected (Director: floating numbers mispositioned,
  need shadow/outlining; numbers always hold the upper-left position
  with a little margin): all 29 numerals re-measured from the
  originals by colour-cluster bbox (.work/numerals/). TL numerals
  upright at measured insets (~6-13px); BR numerals are the opposing
  player's upper-left — rendered rotated 180 with opponent-read
  values (hero-view 6 = 9, 9 = 6). `.tilenum` gained black outline +
  drop shadow. B r5c4 green is 6 (was mis-transcribed as 2).
- Walls replaced with closer clones (Director: 'I don't like the walls
  on both sides. I want walls that are clones of the originals. Not
  identical but closer.'): `stone-block-v2-sunburst.png` (full-bleed
  grey beveled frame, centered inset slate panel at original
  proportion; v1's tan border/small inset rejected) and
  `brick-wall-v4-sunburst.png` (4 rows running bond, original grey,
  moss in joints; v2 cobble blobs and v3 3-row pale rejected).
  Visible subagent `walls-clone-gen`, Sunburst via OpenRouter
  ($0.0452 + $0.0452 + $0.0462), palette anchored on each original,
  exact 74x74. Wired into build_card TILEIMG both faces.
