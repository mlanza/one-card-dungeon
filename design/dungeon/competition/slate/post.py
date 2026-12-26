"""Deterministic post for slate entry: nearest-neighbour 74x74, shared <=64-colour palette
anchored on ref tiles + curated slate/moss ramp (so moss greens survive quantize),
rounded-corner alpha mask (r=9), 4x-on-black previews. PYTHONPATH=/tmp/ocd-pylibs python3 post.py
"""
import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path("design/dungeon/competition/slate")
REFS = ["design/dungeon/originals/stone-block.png", "design/dungeon/successors/tiles/plain-b.png",
        "design/dungeon/successors/tiles/brick-wall-v4.png", "design/dungeon/originals/plain-b.png"]
VARIANTS = ["floor-1", "floor-2"]
RADIUS = 9

# Curated slate-family ramp: bevel highlight -> slate body -> shadow, near-black green-brown joint, moss.
CURATED = [
    "#c3d3dd", "#a9bfcd", "#8fa6b6", "#7d97a9", "#6b8499", "#5a7185", "#4b6073", "#3f5264",
    "#354757", "#2c3b49", "#24313e", "#1b2631", "#141d24",      # slate greys, light->dark
    "#20241c", "#171a12", "#0f120c",                              # near-black green-brown joint/crack
    "#5c7a3a", "#4a662f", "#3a5126", "#6e8f47", "#2e421f", "#86a855",  # moss dark->bright
    "#585044", "#453d33",                                          # green-brown damp earth in joints
]

def hx(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def quantized(path, n, size=None):
    im = Image.open(path).convert("RGB"); im.load()
    if size: im = im.resize(size, Image.NEAREST)
    q = im.quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()
    return [tuple(pal[i*3:i*3+3]) for i in sorted(set(q.getdata()))]

# Palette: refs (cool/dark tones only) + resized raws (slate body actuals) + curated ramp, deduped by distance.
palette = []
def add(c, min_dist2=90):
    for p in palette:
        if sum((a-b)**2 for a, b in zip(c, p)) < min_dist2: return False
    palette.append(c); return True

for c in quantized(REFS[0], 74) + quantized(REFS[2], 74):   # grey stone refs anchor the slate greys
    if c[2] >= c[0] - 6 and sum(c) < 620: add(c)             # keep cool/grey, drop warm tans
for v in VARIANTS:
    for c in quantized(HERE / f"raw-{v}.png", 40, size=(74, 74)):
        add(c, min_dist2=140)
for c in CURATED: add(hx(c), min_dist2=60)                   # curated last-resort guard, may be deduped
palette = palette[:64]
print(f"palette: {len(palette)} colours")
for c in palette: print("#%02x%02x%02x" % c)
(HERE / "palette.json").write_text(json.dumps(
    {"count": len(palette), "colours": ["#%02x%02x%02x" % c for c in palette],
     "sources": "refs stone-block/brick-wall-v4 cool tones + both raws quantize + curated slate/moss ramp"}, indent=1))

def nearest(px):
    return min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)

def rounded_mask(size=74, r=RADIUS):
    m = Image.new("L", (size, size), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size-1, size-1], radius=r, fill=255)
    return m

mask = rounded_mask()
results = {}
for v in VARIANTS:
    raw = Image.open(HERE / f"raw-{v}.png").convert("RGB"); raw.load()
    small = raw.resize((74, 74), Image.NEAREST)
    cache = {}
    out = Image.new("RGB", (74, 74)); pix = []
    for px in small.getdata():
        if px not in cache: cache[px] = nearest(px)
        pix.append(cache[px])
    out.putdata(pix)
    rgba = out.convert("RGBA"); rgba.putalpha(mask)
    dest = HERE / f"{v}.png"; rgba.save(dest)
    # 4x preview on pure black
    prev = Image.new("RGB", (296, 296), (0, 0, 0))
    big = rgba.resize((296, 296), Image.NEAREST)
    prev.paste(big, (0, 0), big)
    prev.save(HERE / f"{v}-on-black-4x.png")
    chk = Image.open(dest); chk.load()
    alpha = chk.getchannel("A"); transparent = sum(1 for a in alpha.getdata() if a == 0)
    colours = len({p[:3] for p in chk.getdata() if p[3] > 0})
    results[v] = {"raw_size": list(raw.size), "final_size": list(chk.size), "mode": chk.mode,
                  "colour_count_opaque": colours, "transparent_corner_px": transparent,
                  "final_path": str(dest), "preview_path": str(HERE / f"{v}-on-black-4x.png")}
    print(v, "raw", raw.size, "final", chk.size, chk.mode, "colours", colours, "transparent_px", transparent)
(HERE / "post-results.json").write_text(json.dumps({"palette_count": len(palette), "radius": RADIUS, "variants": results}, indent=1))
print("done")
