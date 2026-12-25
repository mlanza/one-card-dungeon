# Design work — card art replacement

Everything for the card-art replacement effort lives here, organized by area.
This folder holds images and their provenance docs only — no HTML, JSON, or
generator scripts. The kept work is what a model on OpenRouter (Sunburst)
produced; the earlier Python-drawn work (procedural cast shadows, HTML
wrappers and card assembly) was removed at the Director's direction on
2026-12-25 (recoverable from git history). The assembled card faces in
`dungeon/card/` are the exported PNGs, synced to the live game images in
`images/` at the repo root (`a-side.png` / `b-side.png`; the originals are
`a-side-orig.webp` / `b-side-orig.webp` there) — the game (`main.css` /
`main.js`, `?skin=`) must not break, so nothing the game loads moves.

| Area | Originals (crops from the original cards, the muse) | Successors (fresh work) |
| --- | --- | --- |
| `monsters/` | `originals/` — the 4 figures, tier order, stats, source coords in `monsters/README.md` | `successors/` — accepted sprites + kept raws |
| `attributes/` | `originals/` — health/bow/shield/sword/boots crops | `successors/` — Sunburst icons + raws |
| `dungeon/` | `originals/` — tile crops + `grid-overlay.png` | `successors/` — tiles, tiles2, tiles3; `card/` — assembled A/B face PNGs |

Per-area provenance (coordinates, costs, generation notes) is in each area's
`README.md`.

## Rules for successors (all areas)

- Transparent PNG (RGBA) always; monsters designed and judged on black.
- 16-bit retro pixel style, slight profile staging, no numbers on tiles
  (numerals are the Press Start 2P font layer).
- Cohesion process: frozen style tokens, same canonical references every
  generation, deterministic post-processing (alpha, exact size, palette),
  Director acceptance. Future batches should cluster palette tighter
  (~32-48 colours; trial sprite used 211 mapped from references).
- Agent Python hand-drawing is prototyping only (Director ruling) — not
  production quality, and such work is no longer kept here. Production
  route is OpenRouter prepaid-credit generation (no subscription),
  ceiling set by the Director.

History: moved here from `design/elements/` (originals/successors) on
2026-12-25; Tinka boards were retired the same day at the Director's
direction ("we are not keeping the tinka boards. I am using tinka as a way
of doing the work, but not keeping it") — see the removal checkpoints in
git history.
