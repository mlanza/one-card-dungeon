# Attributes

## Originals (`originals/`)

Crops cut directly from `images/a-side-orig.webp` (431x600) with Pillow;
originals untouched. Coordinates are (x0,y0,x1,y1) in the source. Icons are
the upright hero-edge instances; the top edge reuses the same four ability
icons rotated 180 degrees for the monster. Board order follows the
Director's naming:

- `originals/health.png` — health, the heart beside the hero. A (86,490,121,524)
- `originals/bow.png` — range. A (344,497,394,533)
- `originals/shield.png` — defense. A (264,493,306,536)
- `originals/sword.png` — attack. A (186,497,233,536)
- `originals/boots.png` — speed. A (113,490,166,530)

Notes: crops sit on the card's black ground. Numerals belong to the font
layer — the Director has confirmed the font is already in hand (Press Start
2P), so there is no font work; boxes were tightened to exclude numerals
where they do not overlap the figure. The health heart overlaps its numeral
on the card, and icon crops retain a sliver of the ability-box outline they
overlap.

## Successors (`successors/`)

Sunburst icons + kept raws; `html/` holds the black-ground wrappers
(`attr-{boots,health,range,shield,speed,sword}.html`).

- Range bow v2 (`successors/range-sunburst-v2.png`): corrected take —
  undrawn at rest with straight string, diagonal orientation matching the
  original bow (previous Sunburst bow was pulled/upright, rejected but
  kept in folder as `range-sunburst.png`).
