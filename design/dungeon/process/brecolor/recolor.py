#!/usr/bin/env python3
"""Recolor bfloor6 tile set + grey stairs toward brick-wall-v4 palette.
Deterministic: luminance-keyed mapping onto an exact-colour ramp sampled
from brick-wall-v4.png; green-dominant (mold) pixels preserved
verbatim (their own colours). No image generation.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json

BASE = Path("design/monsters/gen-trials")
IN_DIR = BASE / "tiles3"
BRICK = BASE / "tiles" / "brick-wall-v4.png"
OUT_LOG = Path("design/dungeon/process/brecolor")

JOBS = [
    ("bfloor6-cracks.png",  "bfloor7-cracks.png"),
    ("bfloor6-mold.png",    "bfloor7-mold.png"),
    ("bfloor6-dots.png",    "bfloor7-dots.png"),
    ("bfloor6-chalk.png",   "bfloor7-chalk.png"),
    ("bstairs-grey.png",    "bstairs-grey7.png"),
]

# Brick ramp: exact colours from brick-wall-v4, ordered by luminance.
# Strong red-brown mortar tones only at the bottom (crack cores, lum<=~45
# in the inputs); muted warm browns for dark shading; brick warm greys above.
# v2 (iterated once after v1 read too rusty overall): strong red-brown
# only for crack cores (input lum<=45 -> ramp lum<=43); one muted warm
# step at lum 66 and 83; all mid/high tones on the brick GREY ramp
# (R-G<=8 colours), matching how the brick wall itself reads grey-dominant.
BRICK_RAMP_HEX = [
    "2f190d",  # lum 28  deep mortar
    "391e13",  # lum 35  mortar (largest dark red-brown in brick)
    "38261a",  # lum 40  mortar
    "472813",  # lum 43  mortar
    "4f4234",  # lum 66  muted warm dark grey-brown (dark shading only)
    "554d40",  # lum 75  warm dark grey (3rd most common brick colour)
    "605246",  # lum 83  single muted warm step
    "616054",  # lum 92  neutral warm grey
    "6d6860",  # lum 103
    "726e68",  # lum 109  most common brick colour
    "73746d",  # lum 113  2nd most common brick colour
    "79736d",  # lum 115
    "7c7977",  # lum 121
    "817c7c",  # lum 126
    "86827f",  # lum 130
    "8e8884",  # lum 137
    "9f9891",  # lum 152
    "aea7a1",  # lum 167
    "bab2ab",  # lum 178
]
def hx(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
RAMP = [hx(h) for h in BRICK_RAMP_HEX]
RAMP_LUM = [sum(c) / 3 for c in RAMP]

def is_green(c):
    r, g, b = c
    return g > r + 2 and g > b + 5

def nearest_ramp(lum):
    return min(range(len(RAMP)), key=lambda i: abs(RAMP_LUM[i] - lum))

# verify every ramp colour exists in the brick tile
brick_cols = {c for _, c in Image.open(BRICK).convert("RGB").getcolors(1 << 24)}
missing = [h for h, c in zip(BRICK_RAMP_HEX, RAMP) if c not in brick_cols]
assert not missing, f"ramp colours not in brick tile: {missing}"
print(f"brick ramp verified: {len(RAMP)} colours all present in brick-wall-v4")

report = {"brick_ramp": [f"#{h}" for h in BRICK_RAMP_HEX], "tiles": {}}
shared = set()
mapping_all = {}

for src_name, dst_name in JOBS:
    im = Image.open(IN_DIR / src_name).convert("RGB")
    assert im.size == (74, 74), (src_name, im.size)
    out = Image.new("RGB", im.size)
    px_in = im.load(); px_out = out.load()
    mapping = {}
    greens = set()
    for y in range(74):
        for x in range(74):
            c = px_in[x, y]
            if is_green(c):
                nc = c  # mold greens preserved verbatim
                greens.add(c)
            else:
                lum = sum(c) / 3
                nc = RAMP[nearest_ramp(lum)]
            mapping[c] = nc
            px_out[x, y] = nc
    out.save(IN_DIR / dst_name)
    colors = out.getcolors(1 << 24)
    shared |= {c for _, c in colors}
    mapping_all[src_name] = {f"{k}": f"{v}" for k, v in sorted(mapping.items())}
    hexes = sorted(f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}" for _, c in colors)
    report["tiles"][dst_name] = {
        "source": src_name,
        "colour_count": len(colors),
        "green_pixels_preserved": sum(n for n, c in colors if c in greens),
        "distinct_greens": len(greens),
        "colours": hexes,
    }
    print(f"{dst_name}: {len(colors)} colours, greens={len(greens)} distinct")

report["shared_colour_count"] = len(shared)
assert len(shared) <= 64, len(shared)
print(f"shared palette: {len(shared)} colours (limit 64)")
(OUT_LOG / "palette.json").write_text(json.dumps(report, indent=2))
(OUT_LOG / "mapping.json").write_text(json.dumps(mapping_all, indent=1))

# ---- contact sheets (3x nearest-neighbour) ----
S = 3
def big(im): return im.resize((im.width * S, im.height * S), Image.NEAREST)
def labelled(im, text):
    w, h = im.width, im.height + 18
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    canvas.paste(im, (0, 18))
    d = ImageDraw.Draw(canvas)
    d.text((4, 4), text, fill=(0, 0, 0))
    return canvas

# sheet 1: old vs new per tile
cols = []
for src_name, dst_name in JOBS:
    old = labelled(big(Image.open(IN_DIR / src_name).convert("RGB")), src_name.replace(".png", ""))
    new = labelled(big(Image.open(IN_DIR / dst_name).convert("RGB")), dst_name.replace(".png", ""))
    cols.append(Image.new("RGB", (old.width, old.height + new.height + 6), (200, 200, 200)))
    cols[-1].paste(old, (0, 0)); cols[-1].paste(new, (0, old.height + 6))
sheet = Image.new("RGB", (sum(c.width + 6 for c in cols), max(c.height for c in cols)), (200, 200, 200))
x = 0
for c in cols: sheet.paste(c, (x, 0)); x += c.width + 6
sheet.save(OUT_LOG / "sheet-old-vs-new.png")

# sheet 2: new tiles next to brick wall reference
brick = labelled(big(Image.open(BRICK).convert("RGB")), "brick-wall-v4 (palette src)")
tiles = [brick]
for _, dst_name in JOBS:
    tiles.append(labelled(big(Image.open(IN_DIR / dst_name).convert("RGB")), dst_name.replace(".png", "")))
sheet2 = Image.new("RGB", (sum(t.width + 6 for t in tiles), max(t.height for t in tiles)), (200, 200, 200))
x = 0
for t in tiles: sheet2.paste(t, (x, 0)); x += t.width + 6
sheet2.save(OUT_LOG / "sheet-new-with-brick.png")
print("sheets written")
