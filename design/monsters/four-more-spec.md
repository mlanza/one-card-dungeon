# Four more monsters — spec

A second ladder of four monsters after the accepted set (Beholder T1, Lizard
Man T2, Cave Troll T3, Chimera T4), in the same 16-bit style, produced by the
process in `../README.md` (skin/style rules) and `../../image-replacement.md`
(cohesion process). Stats are fixed **before** images; each sprite prompt is
built from the card's Role + "Shows in sprite" fields.

## Stats first (`range` in `ocd.js` is attack reach)

| Tier | Monster | HP | Spd | Atk | Def | Rng | Role → shows in sprite |
|---|---|---|---|---|---|---|---|
| 1 | TBD (name pending) | 2 | 5 | 3 | 3 | 2 | contact nuisance → sting tentacles trailing below a drifting jelly's bell |
| 2 | Goblin | 3 | 4 | 4 | 4 | 3 | ranged skirmisher → darts, one in each hand |
| 3 | Owlbear | 5 | 3 | 6 | 6 | 2 | melee brute → beak + big talons; upright owl-headed feathered bear |
| 4 | Minotaur | 5 | 2 | 7 | 6 | 2 | lumbering melee brute → battle axe; bent over on Pan-like digitigrade legs; most menacing, allowed to fill the 72×60 box |

- Speed staircases 5/4/3/2. Range 3+ requires a visible ranged feature;
  Rng 2 = short weapon/claws at contact reach.
- Nothing exceeds the existing set's caps (HP≤5, Spd≤5, Atk≤7, Def≤7,
  Rng≤5). The Minotaur matches Cave Troll's Atk 7 cap, is the strongest
  *of these four*, and is the slowest monster in either set (Spd 2).

## Production route (per element, one at a time)

- Model: Sunburst (`openai/gpt-image-2.6-sunburst`) via OpenRouter prepaid;
  Director cost ceiling per batch; per-call cost logged in `process/<job>/`.
  Previous calls: $0.032–$0.045 each.
- References (anchor chaining, same every call): last accepted sprite + one
  accepted-set anchor + the tier's original as muse (top-edge originals —
  spider/skeleton — are upside-down in the source; use the upright
  `ref-*-upright.png` derived in the job folder). Never text-only after the
  first acceptance.
- Prompt template: "16-bit pixel art game sprite of a {young/small/hunched}
  {CREATURE} monster, slight profile facing left: {anatomy}, {signature
  feature held low/small}. {Tier cue sentence incl. power budget}. Match the
  reference sprites' pixel-art style, limited palette, dark outlines and
  two-tone shading. Full body fully inside the frame with empty margin on
  all sides — do not crop {parts}. Plain transparent background, PNG with
  alpha channel. No text, no numbers, no other characters, no scenery."
- Post (deterministic, `post.py`): alpha>10 trim, nearest-neighbour fit to
  the exact box (56×62 standard; 72×60 only for a horizontal apex body —
  the Minotaur), palette mapping to ≤64 colours anchored on references +
  the sprite (reserve exact glow colours where the design has them).
- Judged on black beside the anchors; Director accepts one candidate per
  slot (accept-and-prune); winner's raw kept in `successors/`, losers
  regenerated as the next attempt in the same job folder.

## Power-feel budget

Nothing here may read stronger than the existing apex, **except the
Minotaur by Director exception**: frame-fill rises T1→T4, capped below
Chimera's for T1–T3 (hunched/wary postures, weapons held low and small,
no crowns/auras/spread wings/raised weapons, at most one small glowing
accent at T4, side-by-side audit against Cave Troll and Chimera).
The Minotaur alone is allowed to fill its 72×60 box and read as the
most menacing monster in the set.

## Status

- Tier 1 drifting jelly: **accepted** (attempt 1, $0.045) —
  `successors/drifting-jelly-sprite.png` (56×62, 39 colours); name TBD.
- Tier 2 Goblin: **accepted** (attempt 1, $0.045) —
  `successors/goblin-sprite.png` (56×62, 36 colours); darts, one in each hand.
- Tier 3 Owlbear: **accepted attempt 2** ($0.045; attempts 1 and 3 also
  kept in `process/owlbear/`) — `successors/owlbear-sprite.png`
  (56×62, 29 colours).
- Tier 4 Minotaur: **accepted attempt 1** ($0.039; Director: "perfect") —
  `successors/minotaur-sprite.png` (72×60, 42 colours). Battle axe,
  lumbering, bent over on Pan-like legs, most menacing.
- Filed unused (kept, not in the ladder): the long-armed brute
  (`successors/longarm-sprite.png`, attempt 1 accepted as art then set
  aside by the Director when the ladder was corrected to
  jelly/goblin/Owlbear/Minotaur).
