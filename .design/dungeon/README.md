# Dungeon

## Originals (`originals/`)

Crops cut directly from `images/a-side-orig.webp` / `images/b-side-orig.webp`
(431x600) with Pillow; originals untouched. Coordinates are (x0,y0,x1,y1) in
the source.

### Tiles (5x5 grid)

**Tile module (the basis everything must fit): 74 x 74 px, uniform square**
in source coordinates. Grid box 370 x 370 at origin (30,112) — module
boundaries x=30,104,178,252,326,400 and y=112,186,260,334,408,482.
Evidence: column seams are exactly 74 apart; the first three row seams
are exactly 74 apart from y112; and the game's occupant/dice cells in
`main.css` are 74x74. The drawn lower rows drift: seams at y334->410 and
the tan extending to y485 sit +2/+4px off the module grid — hand-drawn
drift, not a taller module (an earlier 74x75 reading averaged that drift
into a fake pitch and is withdrawn). See `originals/grid-overlay.png`
(ideal module drawn over the A-side). Successor tiles are authored at
exactly 74x74 and carry **no numbers**: numerals belong to the settled
font layer, never printed on a designed tile. Crops below are exact
module cells, one representative per variant; plain tiles' crack patterns
differ tile to tile on the originals, so successors will need several
crack variants at assembly. Numerals printed on tile edges in the
originals are excluded by choosing clean representative cells.

- `originals/plain-a.png` — plain cracked tan (A). A r3c2 (104,260,178,334)
- `originals/stone-block.png` — grey stone block inset in tan (A). A r2c2 (104,186,178,260)
- `originals/stairs.png` — stair tile (A top-right; same motif rotated in other
  corners on both sides). A r1c5 (326,112,400,186)
- `originals/plain-b.png` — plain cracked dark brown (B). B r3c3 (178,260,252,334)
- `originals/brick-wall.png` — grey brick wall (B). B r2c2 (104,186,178,260)

## Successors (`successors/`)

- `successors/tiles/*-sunburst.png` — five successor tiles
  (plain-a, stone-block, stairs, plain-b, brick-wall), Sunburst via
  OpenRouter ($0.22 total), each post-processed to exact 74x74 on a
  shared <=64-colour palette, no numbers. Stone-block inset came out
  smaller than the original's — flagged for iteration. Raws kept in
  the same folder. Sunburst is the Director-noted preferred model
  (pleased with outputs); see image-replacement.md management section.
- `successors/tiles2/*-sunburst.png` — **tile set 2** (Director:
  set 1 was too clone-like): spiral-stairs overlay (fully transparent, sits on a floor
  tile), boulder-wall (single squarish cracked boulder, rounded corners).
  (Cobblestone floor was rejected/removed at Director direction; floors
  use the set-1 tiles similar to the originals.)
  Greyish palette, exact 74x74, no numbers.
- `successors/shadows/{edge,corner,short}-shadow.png` — transparent 74x74
  cast-shadow overlays matching the originals' halftone wall shadows,
  laid directly on floor tiles. Canonical orientation is the bottom
  edge (corner: bottom+right; short: bottom-left half tapering out);
  rotate/flip in-engine as needed. Generated procedurally by
  `successors/make_shadows.py` (measured dot geometry), demo composite included.
- `successors/tiles/plain-a-flat-sunburst.png` — flat base
  plain tile: Sunburst-generated with even lighting, NO baked shading
  (band check: bottom darkness 115 vs mid 117). Layer test HTML in
  `successors/html/` compares: flat alone / shadow asset alone /
  flat+asset composite / flat+CSS gradient shadow / flat+CSS halftone dots.
- Session resume 2026-12-25: prior pile saved as checkpoint `9a6a69d`
  (pushed). Owed [[Hat/Visual Designer]] note posted (Python hand-drawing
  = prototyping only; Sunburst preferred). `nt post` is broken in this
  install — `post.ps1` pipes through a missing `nt blocks` command;
  workaround: `... | nt parse | deno run --allow-all nt.d/note.js update <page>`.
- Layer-test ruling (Director, 2026-12-25): CSS gradient shading does not
  work; CSS halftone dots do. Six dot variants were made
  (`successors/html/layer-dots-{fine,med,coarse}-{dense,sparse}.html`): pitch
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
  identical but closer.'): `successors/tiles/stone-block-v2-sunburst.png`
  (full-bleed grey beveled frame, centered inset slate panel at original
  proportion; v1's tan border/small inset rejected) and
  `successors/tiles/brick-wall-v4-sunburst.png` (4 rows running bond, original grey,
  moss in joints; v2 cobble blobs and v3 3-row pale rejected).
  Visible subagent `walls-clone-gen`, Sunburst via OpenRouter
  ($0.0452 + $0.0452 + $0.0462), palette anchored on each original,
  exact 74x74. Wired into build_card TILEIMG both faces.

## Card assembly (`card/`)

`card/build_card.py` builds the A/B faces (431x600 HTML) from the successor
parts above; `card-{a,b}-v01.png` are the exported PNGs synced to
`images/{a,b}-side.png`; `compare-numerals-{a,b}.png` are numeral-placement
comparisons against the originals.
