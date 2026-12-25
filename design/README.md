# Design — card art replacement: what's here and how to use it

This folder is the durable home of the card-art replacement effort. It
holds **images** (the work itself), **process records** (how each accepted
image was made, so it can be remade or varied), and **provenance docs**.
Scratch lived in `.work/` until 2026-12-25; anything key was rescued into
here before `.work/` was deleted, and the rest (board screenshots, card
iteration screenshots, Python venvs, preview/outtake PNGs) was let go.
The graphics were made using the Hats — the Visual Designer-led hat
process recorded in `image-replacement.md`, under Producer coordination
and the Director's acceptance.
Deleted material remains recoverable from git history.

The live game images stay in `images/` at the repo root — `a-side.png` /
`b-side.png` are the synced replacement faces, `a-side-orig.webp` /
`b-side-orig.webp` the original art. The game (`main.css` / `main.js`,
`?skin=`) must not break, so nothing the game loads moves. Everything else
design-related lives here.

## Layout

Each area (`monsters/`, `attributes/`, `dungeon/`) has the same shape:

| Subfolder | Contents |
| --- | --- |
| `originals/` | Crops cut from the original card sides (431×600, coordinates in the area README). The muse — reference only, never traced. |
| `successors/` | The accepted replacement art: final PNGs plus the kept generator raws (`raw-*.png`). All were made by calling a model on OpenRouter (Sunburst), then deterministic post-processing. |
| `process/<job>/` | The record of how the finals were made (see below). |

`dungeon/` additionally has `card/` — the assembled A/B card faces
(`card-{a,b}-v01.png`, 431×600, synced to `images/{a,b}-side.png`) and the
numeral-placement comparisons (`compare-numerals-{a,b}.png`).

## The process records (`process/`)

One job folder per generation batch, named for what it produced:

- `gen.py` — the generation call: the exact prompt, the model
  (`openai/gpt-image-2.6-sunburst`), size/quality settings, and the
  reference images (by current `design/` path). Needs
  `OPENROUTER_API_KEY` in the environment (never stored in the files).
- `post.py` — the deterministic post-processing that turned a raw model
  output into the final: alpha trim (alpha > 10), nearest-neighbour fit
  to the exact sprite/tile size, palette mapping to ≤64 colours anchored
  on the references. Needs Pillow (`pip install pillow`).
- `*-request.json` — the saved prompt + reference list + model config for
  each attempt (including retries and failed attempts, with `*-error.json`
  where a call failed).
- `*-meta.json` — per-attempt model/provider/usage response metadata,
  including the **cost** of each call.
- `palette*.json`, `post-results.json`, `post-report.json`,
  `cost-summary.json` — the palette actually used and the post-processing
  report (sizes, colour counts) for the batch.

Jobs by area:

- **Monsters** (`monsters/process/`): `lizard-man/` (Tier 2, the first
  accepted sprite), `beholder/` (Tier 1), `chimera/` (Tier 4),
  `cavetroll/` (Tier 3, both kept attempts).
- **Attributes** (`attributes/process/`): `attrs-gen/` (heart, shield,
  sword, boots, and the first bow), `bow-gen/` (the accepted range bow v2).
- **Dungeon** (`dungeon/process/`): `tiles-gen/` (first tile set),
  `tiles2-gen/` (spiral stairs, boulder wall), `plain-variants/`
  (plain-a v2/v3), `walls2/` (stone-block v2, brick-wall v4),
  `flat-tile/` (the flat plain tile), `bfloors/` … `bfloors6/` (the B-side
  grey floor exploration sets, sample sets 1–3, feature sets 4–6, grey
  stairs), `brecolor/` (recolors the bfloor6 set + grey stairs onto the
  brick-wall palette → the bfloor7 set and `bstairs-grey7` used on the
  B face; deterministic script, no generation), and `numerals/`
  (colour-cluster detection over the originals → `clusters-{a,b}.json`,
  the measured numeral positions/colours the card faces were built from).

Not rescued, deliberately: preview/contact-sheet PNGs and attempt raws
that didn't become finals (the kept raws in `successors/` are the
provenance that matters), board screenshots and board-fixing scripts,
card-layout iteration screenshots,
the Python venvs, and the procedural Python cast-shadow work (removed
earlier at the Director's direction — the good work came from the model;
the shadows as drawn are baked into the kept card-face PNGs).

Known gaps for exact reruns: the Lizard Man job's hand-drawn reference
(Candidate E) was discarded earlier, so that one batch can't be replayed
bit-for-bit; some `post.py` scripts also write preview PNGs next to
themselves, which is expected output, not missing input.

## How to use this

- **Just looking for art?** Take finals from `<area>/successors/`; the
  assembled faces are in `dungeon/card/` (and live in `images/` for the
  game). Raws sit alongside finals as `raw-*.png`.
- **Judging a sprite?** View the PNG on black — monsters and icons were
  designed for the card's black ground (transparent PNGs wash out on a
  pale viewer).
- **Remaking or varying an element?** Go to its `process/<job>/`: read
  `*-request.json` for the prompt, refs, and settings; run `gen.py`
  (OpenRouter credit required — costs are in `*-meta.json`, each call is
  a few cents) to get a fresh raw; then run `post.py` (needs Pillow) to
  get the exact-size, palette-mapped final. Paths in the scripts already
  point at the current `design/` layout.
- **Changing the assembled card?** The faces in `dungeon/card/` are kept
  artifacts (the HTML/Python generator that built them was removed at
  the Director's direction; it's in git history if layout work resumes).
  Numeral positions/colours are measured in `dungeon/process/numerals/`.
- **Provenance** (source coordinates, per-element generation notes and
  costs, Director rulings): each area's `README.md`, plus
  `image-replacement.md` at the repo root for the overall plan.

## Rules for successors (all areas)

- Transparent PNG (RGBA) always; monsters designed and judged on black.
- 16-bit retro pixel style, slight profile staging, no numbers on tiles
  (numerals are the Press Start 2P font layer).
- File names carry no model name — an element is its creature/subject
  (`lizard-man-sprite.png`, `brick-wall-v4.png`), never the tool that
  made it.
- Cohesion process: frozen style tokens, same canonical references every
  generation, deterministic post-processing (alpha, exact size, palette),
  Director acceptance.
- Agent Python hand-drawing is prototyping only (Director ruling) and is
  not kept here. Production route is OpenRouter prepaid-credit
  generation (no subscription), ceiling set by the Director.

History: design material moved here from `design/elements/` on 2026-12-25;
the former `.work/` scratch folder was emptied into here and deleted the
same day.
