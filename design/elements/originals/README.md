# Original elements (isolated from card sides)

Crops cut directly from `images/a-side.webp` / `images/b-side.webp` (431x600)
with Pillow; originals untouched. Coordinates are (x0,y0,x1,y1) in the source.

## Monsters (the 4 figures, in toughness order)
Stats are the game's, from `monster(...)` in `ocd.js` — health, speed,
attack, defense, range. The heart numerals on the cards (2/3/5/5) match
health and corroborate the mapping. Successor monsters need **not** be
identical things: each tier's successor may be a different creature
altogether — what carries across a row is the tier's place in the
difficulty ladder, so the set must read as steadily tougher in accord
with the stats, tier 1 weakest to tier 4 toughest. Successors use
16-bit retro pixel graphics, matching the originals' pixel scale.
- `monsters/spider.png` — tier 1, HP2 Spd5 Atk4 Def4 Rng3. A top-right. A (349,44,404,94)
- `monsters/skeleton.png` — tier 2, HP3 Spd4 Atk5 Def4 Rng4. B top-right. B (351,44,404,94)
- `monsters/troll.png` — tier 3, HP5 Spd3 Atk7 Def7 Rng2. A bottom-left. A (31,497,92,562)
- `monsters/dragon.png` — tier 4, HP5 Spd5 Atk5 Def5 Rng5. B bottom-left. B (29,496,92,562)

## Attributes (icons; upright hero-edge instances)
The top edge reuses the same four ability icons rotated 180 degrees for the
monster. Board order follows the Director's naming:
- `attributes/health.png` — health, the heart beside the hero. A (86,490,121,524)
- `attributes/bow.png` — range. A (344,497,394,533)
- `attributes/shield.png` — defense. A (264,493,306,536)
- `attributes/sword.png` — attack. A (186,497,233,536)
- `attributes/boots.png` — speed. A (113,490,166,530)

Notes: crops sit on the card's black ground. Numerals belong to the font
layer — the Director has confirmed the font is already in hand (Press Start
2P), so there is no font work; boxes were tightened to exclude numerals
where they do not overlap the figure. The health heart overlaps its numeral
on the card, and icon crops retain a sliver of the ability-box outline they
overlap.

## Tiles (5x5 grid)
**Tile module (the basis everything must fit): 74 x 74 px, uniform square**
in source coordinates. Grid box 370 x 370 at origin (30,112) — module
boundaries x=30,104,178,252,326,400 and y=112,186,260,334,408,482.
Evidence: column seams are exactly 74 apart; the first three row seams
are exactly 74 apart from y112; and the game's occupant/dice cells in
`main.css` are 74x74. The drawn lower rows drift: seams at y334->410 and
the tan extending to y485 sit +2/+4px off the module grid — hand-drawn
drift, not a taller module (an earlier 74x75 reading averaged that drift
into a fake pitch and is withdrawn). See `tiles/grid-overlay.png` (ideal
module drawn over the A-side). Successor tiles are authored at exactly
74x74 and carry **no numbers**: numerals belong to the settled font
layer, never printed on a designed tile. Crops below are exact module
cells, one representative per variant; plain tiles' crack patterns
differ tile to tile on the originals, so successors will need several
crack variants at assembly. Numerals printed on tile edges in the
originals are excluded by choosing clean representative cells.
- `tiles/plain-a.png` — plain cracked tan (A). A r3c2 (104,260,178,334)
- `tiles/stone-block.png` — grey stone block inset in tan (A). A r2c2 (104,186,178,260)
- `tiles/stairs.png` — stair tile (A top-right; same motif rotated in other
  corners on both sides). A r1c5 (326,112,400,186)
- `tiles/plain-b.png` — plain cracked dark brown (B). B r3c3 (178,260,252,334)
- `tiles/brick-wall.png` — grey brick wall (B). B r2c2 (104,186,178,260)
