# Monsters

## Originals (`originals/`)

Crops cut directly from `images/a-side-orig.webp` / `images/b-side-orig.webp`
(431x600) with Pillow; originals untouched. Coordinates are (x0,y0,x1,y1) in
the source.

The 4 figures, in toughness order. Stats are the game's, from `monster(...)`
in `ocd.js` — health, speed, attack, defense, range. The heart numerals on
the cards (2/3/5/5) match health and corroborate the mapping. Successor
monsters need **not** be identical things: each tier's successor may be a
different creature altogether — what carries across a row is the tier's
place in the difficulty ladder, so the set must read as steadily tougher in
accord with the stats, tier 1 weakest to tier 4 toughest. Successors use
16-bit retro pixel graphics, matching the originals' pixel scale.

- `originals/spider.png` — tier 1, HP2 Spd5 Atk4 Def4 Rng3. A top-right. A (349,44,404,94)
- `originals/skeleton.png` — tier 2, HP3 Spd4 Atk5 Def4 Rng4. B top-right. B (351,44,404,94)
- `originals/troll.png` — tier 3, HP5 Spd3 Atk7 Def7 Rng2. A bottom-left. A (31,497,92,562)
- `originals/dragon.png` — tier 4, HP5 Spd5 Atk5 Def5 Rng5. B bottom-left. B (29,496,92,562)

## Successors (`successors/`)

- `lizardman-profile-v01.png` was Candidate E, the hand-drawn reference used
  to generate the winner; removed with the other options.
- **Accepted: Lizard Man, Tier 2 (AI Sunburst).** Generated via OpenRouter
  (`openai/gpt-image-2.6-sunburst`, $0.032) from Candidate E + troll/dragon
  references, transparent PNG, post-processed to 56x62 sprite spec.
  Raw and final sprite: `successors/raw-lizard-man.png`,
  `successors/lizard-man-sprite.png` (transparent sprite, judged on
  black as monsters appear on black).
- All other candidate options (hand-drawn lizard variants, crab, wasp,
  mushroom imp, Nano Banana take) were removed at the Director's direction
  as subpar — board items deleted and files discarded. The Sunburst raw
  is kept as provenance.
- `successors/chimera-sprite.png` — **Chimera, Tier 4**
  (the big monster; Director-directed). Sunburst via OpenRouter ($0.039),
  references: accepted lizard man + dragon + troll. Transparent PNG
  requested and verified; post-processed to 72x60, <=64 colours. Placed
  variant includes sprite-derived flame colours so the breath reads hot
  (literal references-only palette version kept as
  `chimera-sprite-refpalette.png`; raw kept alongside).
- `successors/beholder-sprite.png` — **Beholder, Tier 1**.
  Sunburst via OpenRouter ($0.045), references: accepted lizard man +
  chimera + spider (Tier 1 muse). Small young beholder, three-quarter
  profile, gold eye-ray spark (ranged), transparent PNG verified,
  56x62, 41 colours (glow colours reserved in palette). Raw kept in
  `successors/`.
- `successors/drifting-jelly-sprite.png` — **Drifting Jelly, new Tier 1**
  (second ladder; see `four-more-spec.md`). Sunburst via OpenRouter
  ($0.045, attempt 1 accepted), references: lizard man + beholder anchors +
  spider muse (upright). Transparent PNG, 56x62, 39 colours. Stats:
  HP2 Spd5 Atk3 Def3 Rng2 (contact sting tentacles). Name TBD.
- `successors/goblin-sprite.png` — **Goblin, new Tier 2**
  (second ladder; see `four-more-spec.md`). Sunburst via OpenRouter
  ($0.045, attempt 1 accepted as excellent), references: drifting jelly +
  lizard man anchors + skeleton muse (upright). Transparent PNG, 56x62,
  36 colours. Stats: HP3 Spd4 Atk4 Def4 Rng3 (darts, one in each hand).
- `successors/longarm-sprite.png` — **Long-armed Brute — filed unused**
  (kept per Director; not in the second ladder). Sunburst via OpenRouter
  ($0.045, attempt 1, accepted as art then set aside), references: goblin
  + lizard man anchors + troll muse. Transparent PNG, 56x62, 31 colours.
  HP5 Spd3 Atk6 Def6 Rng2 (low club, long clawed arms). Name TBD.
- `successors/owlbear-sprite.png` — **Owlbear, new Tier 3**
  (second ladder; see `four-more-spec.md`). Sunburst via OpenRouter
  (attempt 2 accepted, $0.045; attempts 1 and 3 kept in
  `process/owlbear/`), references: longarm + lizard man anchors + dragon
  muse; tall upright stance from the Director-supplied inspiring images
  in `inspiring/` (traits only, fresh art). Transparent PNG, 56x62,
  29 colours. Stats: HP5 Spd3 Atk6 Def6 Rng2 (melee brute, beak + talons).
- `successors/minotaur-sprite.png` — **Minotaur, new Tier 4**
  (second ladder; see `four-more-spec.md`). Sunburst via OpenRouter
  ($0.039, attempt 1 accepted as perfect), references: owlbear + lizard
  man anchors + dragon muse. Transparent PNG, 72x60, 42 colours. Stats:
  HP5 Spd2 Atk7 Def6 Rng2 (battle axe; bent over on Pan-like legs;
  most menacing, allowed to fill the box).
- `successors/cavetroll-sprite.png` — **Cave Troll, Tier 3**.
  Sunburst via OpenRouter (visible subagent cave-troll-gen),
  references: lizard + chimera + beholder anchors + troll muse.
  Frame-filling hunched brute (Director brief: too big for the spot),
  transparent PNG, 64x64 sprite spec. Raw kept in `successors/`.
