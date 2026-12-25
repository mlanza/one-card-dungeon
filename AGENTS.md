# One Card Dungeon

- Card-art replacement work lives in `.design/` (by area: `monsters/`,
  `attributes/`, `dungeon/` — originals, successors, raws, provenance in
  each area's `README.md`). The authoritative queue and process record is
  `image-replacement.md`; if they disagree, that file wins.
- Live game images stay in `images/` (`a-side.png`/`b-side.png` are the
  synced replacement faces; `?skin=orig` serves the original webp art).
  Never break `main.css`/`main.js` image paths when reorganizing `.design/`.
- Commit with `save --agent -m "<subject>" -m "<details>"` (see the
  Committing Changes skill), one bite at a time.
