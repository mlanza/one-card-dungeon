import json, pathlib
from PIL import Image, ImageDraw

# Deterministic post for ember entry. Run from project root:
# PYTHONPATH=/tmp/ocd-pylibs python3 design/dungeon/competition/ember/post.py
HERE = pathlib.Path("design/dungeon/competition/ember")
REFS = ["design/dungeon/originals/plain-a.png", "design/dungeon/successors/tiles/plain-a.png"]
VARIANTS = ["floor-1", "floor-2"]
RADIUS = 9  # px at 74px, slab corner rounding

def load_rgb(p):
    im = Image.open(p).convert("RGB"); im.load(); return im

def warm_shift(px):
    r, g, b = px
    return (min(255, int(r * 1.18 + 38)), int(g * 0.72), int(b * 0.52))

def quantize_colours(pixels_img, n):
    q = pixels_img.quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()
    used = sorted(set(q.getdata()))
    return [tuple(pal[i*3:i*3+3]) for i in used]

# --- palette: <=64, anchored on refs (warm-shifted to terracotta) + the raws (sprite source) ---
ref_strip = Image.new("RGB", (74 * len(REFS), 74))
for i, r in enumerate(REFS):
    ref_strip.paste(load_rgb(r), (i * 74, 0))
shifted = Image.new("RGB", ref_strip.size)
shifted.putdata([warm_shift(px) for px in ref_strip.getdata()])
palette = quantize_colours(shifted, 32)

raw_small = {}
for v in VARIANTS:
    raw_small[v] = load_rgb(HERE / f"raw-{v}.png").resize((74, 74), Image.NEAREST)
raw_strip = Image.new("RGB", (74 * len(VARIANTS), 74))
for i, v in enumerate(VARIANTS):
    raw_strip.paste(raw_small[v], (i * 74, 0))
palette += quantize_colours(raw_strip, 32)

# dedupe near-identical palette entries, keep <=64
dedup = []
for c in palette:
    if all(sum((a-b)**2 for a, b in zip(c, d)) > 30 for d in dedup):
        dedup.append(c)
palette = dedup[:64]
print(f"palette colours: {len(palette)}")
for c in palette:
    print("#%02x%02x%02x" % c)
(HERE / "palette.json").write_text(json.dumps(
    {"count": len(palette), "colours": ["#%02x%02x%02x" % c for c in palette],
     "anchor": "32 median-cut colours from warm-shifted refs (originals/plain-a + successors/tiles/plain-a) + 32 median-cut colours from resized raws; near-dupes (<30 sqdist) dropped"},
    indent=1))

def nearest(px, cache):
    if px not in cache:
        cache[px] = min(palette, key=lambda c: (px[0]-c[0])**2 * 0.30 + (px[1]-c[1])**2 * 0.59 + (px[2]-c[2])**2 * 0.11)
    return cache[px]

# rounded-corner alpha mask, stepped (supersampled then NEAREST downscale)
big = Image.new("L", (296, 296), 0)
ImageDraw.Draw(big).rounded_rectangle([0, 0, 295, 295], radius=RADIUS * 4, fill=255)
mask = big.resize((74, 74), Image.NEAREST).point(lambda a: 255 if a > 127 else 0)

results = {}
for v in VARIANTS:
    cache = {}
    mapped = Image.new("RGB", (74, 74))
    mapped.putdata([nearest(px, cache) for px in raw_small[v].getdata()])
    final = mapped.convert("RGBA")
    final.putalpha(mask)
    dest = HERE / f"{v}.png"
    final.save(dest)
    # preview: 4x nearest on pure black
    preview = Image.new("RGBA", (296, 296), (0, 0, 0, 255))
    preview.alpha_composite(final.resize((296, 296), Image.NEAREST))
    preview.convert("RGB").save(HERE / f"{v}-on-black-4x.png")
    chk = Image.open(dest).convert("RGBA"); chk.load()
    opaque = [px for px in chk.getdata() if px[3] > 0]
    results[v] = {
        "raw_size": list(load_rgb(HERE / f"raw-{v}.png").size),
        "final_size": list(chk.size),
        "colour_count_opaque": len(set(opaque)),
        "transparent_px": sum(1 for px in chk.getdata() if px[3] == 0),
        "corner_px": [chk.getpixel((0, 0)), chk.getpixel((73, 0)), chk.getpixel((0, 73)), chk.getpixel((73, 73))],
        "final_path": str(dest),
    }
    print(v, results[v])

(HERE / "post-results.json").write_text(json.dumps({"palette_count": len(palette), "radius_px": RADIUS, "variants": results}, indent=1))
print("done")
