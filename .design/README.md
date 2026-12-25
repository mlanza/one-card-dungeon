# Design work — card art replacement

Everything for the card-art replacement effort lives here, organized by area.
The live game images stay in `images/` at the repo root (`a-side.png` /
`b-side.png` are the synced replacement faces, `a-side-orig.webp` /
`b-side-orig.webp` the originals) — the game (`main.css`/`main.js`, `?skin=`)
must not break, so nothing the game loads moves.

| Area | Originals (crops from the original cards, the muse) | Successors (fresh work) |
| --- | --- | --- |
| `monsters/` | `originals/` — the 4 figures, tier order, stats, source coords in `monsters/README.md` | `successors/` — accepted sprites + kept raws, `html/` black-ground wrappers |
| `attributes/` | `originals/` — health/bow/shield/sword/boots crops | `successors/` — Sunburst icons + raws; `html/` wrappers |
| `dungeon/` | `originals/` — tile crops + `grid-overlay.png` | `successors/` — tiles, tiles2, tiles3, cast shadows (`make_shadows.py`), layer-test `html/`; `card/` — `build_card.py` + generated A/B faces |

Per-area provenance (coordinates, costs, generation notes) is in each area's
`README.md`.

## Rebuilding the card faces

```sh
python3 .design/dungeon/card/build_card.py   # writes card-a-v01.html / card-b-v01.html in place
```

Then export the PNGs (431×600 screenshot of each HTML) to
`.design/dungeon/card/card-{a,b}-v01.png` and sync them to
`images/{a,b}-side.png` for the game; bump the `?v=` cache version in
`main.css` if the PNGs change. Card flip = the `FLIP` toggle in
`build_card.py` (rotate the whole card 180°, never tweak elements).

## Rules for successors (all areas)

- Transparent PNG (RGBA) always; monsters designed and judged on black.
- 16-bit retro pixel style, slight profile staging, no numbers on tiles
  (numerals are the Press Start 2P font layer, in `build_card.py`).
- Cohesion process: frozen style tokens, same canonical references every
  generation, deterministic post-processing (alpha, exact size, palette),
  Director acceptance. Future batches should cluster palette tighter
  (~32-48 colours; trial sprite used 211 mapped from references).
- Agent Python hand-drawing is prototyping only (Director ruling) — not
  production quality. Production route is OpenRouter prepaid-credit
  generation (no subscription), ceiling set by the Director.

`make_shadows.py` needs Pillow (`pip install pillow`); it regenerates the
cast-shadow overlays in `dungeon/successors/shadows/`.

Moved here from `design/elements/` (originals/successors) on 2026-12-25;
Tinka boards were retired at the Director's direction ("we are not keeping
the tinka boards. I am using tinka as a way of doing the work, but not
keeping it") — see the removal checkpoint in git history.
