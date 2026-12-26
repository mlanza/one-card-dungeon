"""Round-2 deterministic post: nearest-neighbour 74x74, map to the UNCHANGED round-1 palette
(palette.json, 49 colours), rounded-corner mask r=9, 4x-on-black previews.
PYTHONPATH=/tmp/ocd-pylibs python3 post2.py"""
import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path("design/dungeon/competition/slate")
palette = [tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) for c in json.loads((HERE/"palette.json").read_text())["colours"]]
VARIANTS = ["floor-3", "floor-4", "stairs", "wall"]
RADIUS = 9
print(f"palette (round-1, unchanged): {len(palette)} colours")

def nearest(px):
    return min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)

mask = Image.new("L", (74, 74), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, 73, 73], radius=RADIUS, fill=255)

results = {}
for v in VARIANTS:
    raw = Image.open(HERE / f"raw-{v}.png").convert("RGB"); raw.load()
    small = raw.resize((74, 74), Image.NEAREST)
    cache = {}; out = Image.new("RGB", (74, 74)); pix = []
    for px in small.getdata():
        if px not in cache: cache[px] = nearest(px)
        pix.append(cache[px])
    out.putdata(pix)
    rgba = out.convert("RGBA"); rgba.putalpha(mask)
    dest = HERE / f"{v}.png"; rgba.save(dest)
    prev = Image.new("RGB", (296, 296), (0, 0, 0))
    big = rgba.resize((296, 296), Image.NEAREST); prev.paste(big, (0, 0), big)
    prev.save(HERE / f"{v}-on-black-4x.png")
    chk = Image.open(dest); chk.load()
    transparent = sum(1 for a in chk.getchannel("A").getdata() if a == 0)
    colours = len({p[:3] for p in chk.getdata() if p[3] > 0})
    results[v] = {"raw_size": list(raw.size), "final_size": list(chk.size), "mode": chk.mode,
                  "colour_count_opaque": colours, "transparent_corner_px": transparent,
                  "final_path": str(dest), "preview_path": str(HERE / f"{v}-on-black-4x.png")}
    print(v, "raw", raw.size, "final", chk.size, chk.mode, "colours", colours, "transparent_px", transparent)
(HERE / "post-results-round2.json").write_text(json.dumps(
    {"palette_source": "palette.json (round-1, unchanged)", "palette_count": len(palette), "radius": RADIUS, "variants": results}, indent=1))
print("done -> post-results-round2.json")
