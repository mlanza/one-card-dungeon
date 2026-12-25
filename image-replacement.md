# Image Replacement — One Card Dungeon

> Read this first when starting work on replacing the card art in this repo.
> It is the project description for the image-replacement effort: what we are
> replacing, in what order, under whose hats, and how this project teaches the
> Factory to produce cohesive graphics.

## Why this project exists

This repo is the guinea pig for cohesive graphics production.

The existing card art is excellent, and it is also a pile of discrete images
assembled into a single card. That makes this project an ideal testbed for the
skill the Director covets most in AI graphics work: producing a whole set that
looks like it came from the same artist in the same session — no “AI drift”
between one element and the next.

The long-term goal is a **replacement card with the same proportional
elements** as the original. The immediate goal is smaller and more deliberate:
**author the individual images** — tiles, portraits, icons, numerals — as a
cohesive set, then assemble them into that replacement card. Defining the
skill [[Producing Cohesive Images]] happens here, from real work, not in the
abstract.

This is also how the Factory learns. Lessons are captured in this repo first;
the portions that generalize get promoted into Notes skills and general
knowledge. See “How this project feeds the Factory” below.

## What “the card” is today

The game renders one physical card on screen. Its anatomy, from
`images/a-side.webp` and `images/b-side.webp` (each 431×600):

- A **5×5 dungeon grid** of stone or packed-earth tiles, in several variants:
  plain cracked tiles, tiles with grey stone blocks, brick walls (B-side),
  and stair tiles in the corners
- **Colored pixel numerals** on tile edges, oriented for the player across
  the table (rotated 180°), in red, blue, green, yellow, and pink
- **Ability boxes** along the top and bottom edges: black rounded boxes
  holding an icon (bow, shield, sword, boots) over a large white numeral —
  the hero’s abilities on one edge, the monster’s on the other, one edge
  rotated for the opposing player
- **Four monster figures**, one in each corner area, each with its heart:
  spider (A-side top-right) and skeleton (B-side top-right) along the top
  edge; troll (A-side bottom-left, green) and dragon (B-side bottom-left,
  purple) along the bottom. These are the game's four monster types in
  `ocd.js` — spider, skeleton, troll, dragon — cornered by level band:
  A-side serves spider/troll levels, B-side skeleton/dragon (`main.css`)

Alongside the card faces, the game uses other discrete images:

| File | Size | Role in the game |
| --- | --- | --- |
| `images/a-side.webp` | 431×600 | Level card, A-side; used as a CSS background, cropped by `background-position` per level band in `main.css` |
| `images/b-side.webp` | 431×600 | Level card, B-side; same treatment |
| `images/dice.png` | 171×83 | Sprite sheet of the six energy die faces, stepped through with `background-position` |
| `images/monster-dice.png` | 171×83 | Same, for monster dice |
| `images/sceptre.png` | 1184×1184 | The Sceptre of M’Guf-yn, the victory token, positioned over the grid |
| `media/banner.webp` | 424×600 | README banner art |
| `media/sword.png` | 1024×1024 | Sword artwork |

The board font is **Press Start 2P** (imported in `main.css`) — part of the
visual identity any replacement must respect or deliberately supersede.
Font work is settled: the Director confirmed the needed font is already in
hand, so numerals are not an isolation/authoring task here.

Integration constraints already in the code, which a replacement must preserve
unless the Director explicitly agrees to change them:

- `#dungeon` is 432px wide; the side images are positioned with
  `background-position: center -18px` or `center -107px` depending on level
  band, and rotated 0° or 180°. A replacement card must keep the same
  proportions and crop behavior, or the CSS must be updated in the same change
  and re-verified visually in the running game
- Dice faces are a 3×2 sprite sheet stepped at fixed pixel offsets
  (`0, -74px, -147px` horizontally; `0, -77px` vertically). Replacement dice
  must match that geometry or the CSS offsets must change with them

## Scope and phases

### Phase 0 — Inventory (do this first)

- TODO [#B] Identify the card’s elements and isolate reference images of
  them from the originals — monsters, attributes and dungeon tiles done
  (see `design/elements/originals/`); dice faces and sceptre remain. The
  originals are a muse, an inspiration: there is no reason to separate
  out the original’s layers or trace/redraw from it. Proportions of the
  original layout are still measured as the target the final assembly
  must fit
- TODO Extract the style tokens the original art obeys: palette (stone
  browns, box blacks, numeral colors), pixel scale, outline treatment,
  shading style. Record them in this repo — they are the cohesion contract.
  First token settled: the **tile module is a uniform 74×74px square** in
  431×600 source coordinates (grid 370×370 at origin (30,112); column
  seams exactly 74 apart, first row seams exactly 74, game cells 74×74;
  drawn lower rows drift ≤4px — evidence in
  `design/elements/originals/README.md` and `tiles/grid-overlay.png` on
  the Dungeon tiles board). Everything must fit within the single tile,
  and designed tiles carry **no numbers** — numerals are the font layer
  Consistency is maintained by authoring every part fresh under these
  tokens (16-bit retro pixel style), not by dissecting the original
- TODO Decide and record, per element, how it will be authored: generated
  raster or hand-composed CSS/SVG, always fresh work in the shared style.
  The Director’s standing preference is web-native and CSS-leaning; raster
  generation is used where the element genuinely needs it, and any paid
  generation requires his explicit approval and a cost ceiling. Parts are
  assembled into the replacement card at the end (Phase 2). The
  Director has noted Sunburst (OpenRouter openai/gpt-image-2.6-sunburst)
  in the Visual Designer role as the preferred production model — he is
  overall pleased with its outputs (lizard man accepted; chimera,
  beholder, cave troll and dungeon tiles generated with it)

### Phase 1 — Author the cohesive element set

- TODO Produce replacement elements one kind at a time — portraits first,
  then icons and ability boxes, then tiles, then numerals and dice — each
  checked against the original element it replaces and against its siblings
- TODO Keep a seed/prompt/token log per element so the set is reproducible
  and auditable. Same session, frozen style parameters, canonical
  references: that discipline is what “same artist” means in practice
- TODO Audit the whole set side by side, on a grid, before calling any
  element done. Drift is judged set-wide, not element by element

### Phase 2 — Assemble the replacement card

- TODO Compose the replacement A-side and B-side at 431×600 with the same
  proportional layout as the originals
- TODO Compare assembled replacements against the originals at 100% and at
  small size. Differences should be intentional and approved, not drift

### Phase 3 — Integrate into the game (only on approval)

- TODO Swap the image assets (and CSS geometry only if the proportions
  deliberately changed), then play the game: dice faces, level bands,
  rotations, sceptre placement, victory and defeat screens
- TODO Run the existing checks (`deno task test:pathfinding`,
  `deno task test:los`) and confirm nothing else moved. Gameplay logic in
  `ocd.js`/`main.js` is out of scope for this effort unless an image change
  forces a display-only adjustment

Out of scope until the Director says otherwise: changing game rules or
domain logic, replacing the banner or sword media, publishing anything,
and deleting or overwriting the original art. **Originals are canonical
references and stay untouched** until a replacement is accepted.

## Who does the work — the visual roles

This project is also where the Factory’s visual roles get built out. The hats
below are deliberately skeletal; this guinea pig project is how they earn
their instructions. Expect each role to be amended from what this work teaches.

- **[[Hat/Visual Designer]]** `@visualdesigner` — owns this effort’s core:
  flat composition for the web, the card’s layout and proportions, and the
  cohesion of the element set. Skills: [[Composing Flat Graphics with HTML, CSS, and SVG]],
  [[Inspecting Visual Work with Playwright Screenshots]], [[Presenting Work on Tinka Boards]],
  plus [[Producing Cohesive Images]] — the skill this project exists to define
- **[[Hat/Motion Designer]]** `@motiondesigner` — not central to static
  image replacement, but this is a board game for online play, so its
  responsibilities arrive with integration: dice rolls, monster movement,
  and transitions must feel like the same world as the new art. Skills:
  [[Animating with CSS Transitions and Keyframes]], [[Animating Board Game Play with CSS]],
  [[Animating Timelines with GSAP]]
- **[[Hat/Video Maker]]** `@videomaker` — the eventual record of the work:
  capturing gameplay with the replacement art, and any promo or playthrough
  video done deliberately rather than screen-recorded casually. Skills:
  [[Rendering Videos with Remotion]], [[Assembling Videos with ffmpeg]]
- **[[Hat/Producer]]** — leads the engagement: owns the queue below, the
  batch boundary, and returning work for the Director’s inspection. Delegation
  to the hats above is the Producer’s call, not the workers’
- **[[Hat/Factory Designer]]** `@factorydesigner` — responsible for improving
  the system itself. Watches this project for lessons about cohesive
  production, proposes their promotion from this repo into Notes skills
  (starting with [[Producing Cohesive Images]]), and ensures each batch makes
  the next batch better. The Factory Designer improves how the work is done;
  the Producer owns getting this card done

Every agent starting here should seed context from Notes rather than searching
the catalogue mid-work: `nt about` the hats and skills named above. The
Director’s standing preferences apply throughout — web is the canvas of
choice, lean simple, rely on CSS where CSS honestly carries the piece.

## Definition of Done

- **Per element:** authored at the measured proportion of its original,
  saved in this repo, screenshot-verified beside the original and beside
  its sibling elements, with seed/prompt/token provenance logged. “Looks
  fine alone” is not done; “belongs with the set” is the bar
- **Per set:** the whole element grid passes a drift audit — palette,
  pixel scale, outline, and shading consistent across portraits, icons,
  tiles, and numerals — and the Director has accepted it at an inspection
  boundary
- **Per card:** assembled A-side and B-side at 431×600, same proportional
  layout, compared against originals at 100% and small size with differences
  intentional and approved
- **Integrated (Phase 3):** the running game displays the replacement card
  correctly at every level band and rotation, dice and sceptre included,
  existing tests pass, and the Director has accepted it in play

An empty queue does not prove any of this. Evidence per phase, judgement by
the Director at each boundary.

## How this project feeds the Factory

- Capture lessons here first, in this repo and its working docs, with
  evidence and uncertainty visible — module by module, element by element
- When a lesson generalizes beyond this card (a cohesion technique, a
  prompt discipline, a token-extraction method), [[Hat/Factory Designer]]
  proposes its promotion, through [[Knowledge Gardener]] and with the
  Director’s direction, into [[Producing Cohesive Images]] and related
  Notes skills. This file’s phase notes are the raw material; Notes receives
  only the portion that travelled
- Work is tracked as a flat queue (see Phases above): expand only the
  nearest step, finish it against its Definition of Done, then advance.
  Context resets hand off through the queue and these docs — a reset renews
  capacity, never authority
- Reviewing graphics work happens on boards: present elements and assembled
  cards through [[Presenting Work on Tinka Boards]] so the Director judges
  rendered work with links and pictures, and comments land where the work is

## How this work is managed (Tinka + hats)

Set up before Phase 0 begins; this section is the process record the
[[Hat/Factory Designer]] refines from real work here.

- **Tinka board manages the visible work; this file remains the authoritative
  queue.** Board `image-replacement` (“Image Replacement”, in
  `design/boards/`) is the hub: it holds the phase plan, the original A/B
  sides as canonical references, this document, and the still-open /
  decided lists. Each element kind lives on its own child board nested
  under the hub — Monsters, Attributes, Dungeon tiles (dice/sceptre
  later) — and every child board shows both original card sides at its
  top as muse reference (the same items referenced, never duplicated). If the board
  and this file ever disagree, this file wins and the board is corrected to
  match — never keep two queues. Start or return to boards with
  `node tinka/app/cli.mjs start --config tinka/local/config.json` every time;
  the printed URL/port is this instance’s current address, not a durable
  identity to hard-code elsewhere
- **Gitignore contract:** `tinka/app/` (replaceable, recreatable by
  `node tinka/setup.mjs`) and `tinka/local/` (machine-local config/logs) stay
  ignored — in both the root `.gitignore` and `tinka/.gitignore`. Durable
  board material in `design/boards/` travels with Git, including
  `.state/notes.json`. Verify with `git check-ignore` / `git status` after
  any ignore change, rather than assuming a dot-folder is ignored
- **Hats:** [[Hat/Factory Designer]] owns refining this process — capture
  lessons here first, propose promotions to Notes only through
  [[Knowledge Gardener]] with the Director’s direction. [[Hat/Producer]] owns
  the queue, batch boundaries, and returning work for inspection. Specialist
  hats ([[Hat/Visual Designer]] etc.) make the work
- **Element areas on the board (Phase 0 in progress):** individual images are
  isolated from the originals into `design/elements/originals/` as muse
  references — not layers separated out for tracing (provenance
  and source coordinates in its README; originals untouched) and placed on
  their child boards — **Monsters** (the 4 figures in toughness
  order: spider HP2, skeleton HP3, troll HP5, dragon HP5 — full stats in
  `design/elements/originals/README.md`) and **Attributes** (health =
  heart, range = bow, defense = shield, attack = sword, speed = boots)
  and **Dungeon tiles** (plain A cracked tan, stone-block, stairs, plain B
  cracked dark, brick wall — plain successors will need several crack
  variants, as crack patterns differ per tile on the originals).
  To the right of each original sits a reserved successor slot aligned by
  difficulty tier; authored successor options will be added there. Monster
  successors need **not** be identical things — each tier may be a different
  creature altogether; what they must carry is the tier's place in the
  ladder, steadily tougher in accord with the stats. All successors use
  **16-bit retro pixel graphics**, matching the originals' pixel scale and
  palette discipline. Dice, sceptre and any remaining elements follow as
  new areas
- **Production art quality (Director ruling):** agent hand-drawing in
  Python/Pillow is prototyping only — its quality is not sufficient for
  production sprites, and that limitation is noted in the Visual Designer
  role. Production sprites are AI-generated (English prompt + canonical
  references) via OpenRouter prepaid credits (no subscription; trial
  ceiling set by the Director), then deterministic post-processing
  (alpha/size/palette) and Director acceptance. Sunburst/GPT Image
  outperformed Nano Banana on a first lizard-man trial (framing,
  transparency); process: frozen style tokens, same references every
  call, anchor chaining from accepted sprites, drift audit on the hub
- **Subagents (Producer’s call, not a default):** warranted only when an
  isolated context, parallelism, or a specialist focus earns its overhead —
  e.g. auditing one element kind against the originals while another is
  authored, or independent screenshot verification. Sequential setup and
  shared-context decisions stay with the lead. Any worker who puts work on a
  board hands back its Tinka link; links are passed on, never replaced with
  file paths

## Open questions to settle as Phase 0 proceeds

- Which elements are generated raster, which are composed in CSS/SVG, and
  which are redrawn by hand-tuned code? Decide per element, record why
- What generation toolchain is actually available and affordable on this
  machine? The existing skill page names one; verify before relying on it,
  and keep any spend under an explicit Director-approved ceiling
- How faithful must replacements be — new art in the original’s proportions
  and spirit, or closer replication? The Director decides at the first
  element inspection; do not guess at consequential style questions

## Card flip convention (Director)

- **Flip / rotate = rotate the whole card 180°** (opposing-player view).
  It is a single toggle (`FLIP`) in `successors/card/build_card.py`:
  set it, rerun the generator, done — and flip back the same way. Never
  simulate a flip by tweaking individual elements. The CSS replacement
  currently sits flipped (FLIP on) so the opposing-player side can be
  inspected; the originals on the Card board stay upright as reference.

## Consistency process (learned here — proposed for [[Producing Cohesive Images]])

How cohesion is actually maintained in this project, in layers:

1. **Frozen tokens first.** Tile module 74x74; sprite box 56x62 (72x60
   only for a horizontal apex body); shared palette; dark outlines,
   two-tone band shading, no gradients; slight-profile staging; designed
   on black (monsters appear on black); transparent PNG files; no
   numbers on designed tiles (font layer separate)
2. **Same references on every generation:** the originals (muse) plus the
   last accepted sprite (anchor chaining). Originals never drop out, so
   the chain cannot wander. Text-only generation is not used after the
   first acceptance
3. **One production model**, chosen by elimination trial (Sunburst over
   Nano Banana: framing/clipping), same prompt template with only
   creature/pose/weapon slots varying; cost ceiling per batch
4. **Visible subagents** (Director ruling): generation workers run as
   visible interactive subagents in Herdr, under a bounded contract
   (model, prompt, references, ceiling, post-process spec, no board/doc
   edits — Producer integrates). Batch/invisible runs are not used
5. **Deterministic post-process is the enforcement layer:** verify alpha,
   zero alpha<=10 haze, trim, nearest-neighbour fit to the exact box,
   map to a <=64-colour palette (reserve exact accent colours for glows
   and flames so they cannot wash to bone-white), report colour count
6. **Judge on black, in sections:** originals row above, candidates row
   below aligned by tier column, stats under every image; transparent
   PNGs shown through black HTML wrappers (Tinka panel viewport has a
   fixed pale ground — paper colour does not reach it)
7. **Acceptance and pruning:** the Director accepts one candidate per
   slot; losers are deleted (board items and files), the winner's raw is
   kept as provenance and the winner joins the anchor set. Hand-coding
   sprites in Python is prototyping only (quality ruling) — code is for
   pipeline and QA, not final art
8. **Provenance per take:** model/endpoint, prompt, references in order,
   seed where supported, usage/cost from the response, raw + final
   paths, alpha/size/palette-count checks — in `successors/README.md`

Proposed encoding into [[Producing Cohesive Images]]: items 4-8 above
(visible-subagent contract, post-process spec with accent reservation,
on-black HTML-wrapper presentation for Tinka panels, accept-and-prune
protocol, mandatory margin/no-crop prompt clause, palette cap). The
skill already covers mise en place, reference-based generation, and
QA validation; it does not yet cover these enforcement details.
