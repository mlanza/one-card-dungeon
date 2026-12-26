import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent

def load(p):
    im = Image.open(p).convert("RGBA"); im.load(); return im

floor1 = load(HERE / "floor-1.png")
floor2 = load(HERE / "floor-2.png")
prefit = load(HERE / "raw-wall-2.png").resize((74, 74), Image.NEAREST)

# Extended palette <=64: mediancut on refs (floor-1, floor-2) + sprite (wall-2,
# double-weighted so white/grey limestone tones earn palette slots alongside sand).
strip = Image.new("RGB", (74 * 4, 74))
strip.paste(floor1.convert("RGB"), (0, 0))
strip.paste(floor2.convert("RGB"), (74, 0))
strip.paste(prefit.convert("RGB"), (148, 0))
strip.paste(prefit.convert("RGB"), (222, 0))
q = strip.quantize(colors=64, method=Image.MEDIANCUT)
pal = q.getpalette()
palette = [tuple(pal[i * 3:i * 3 + 3]) for i in range(64)]
palette = [palette[i] for i in sorted(set(q.getdata()))]
print(f"palette colours used: {len(palette)}")
for c in palette: print("#%02x%02x%02x" % c)
(HERE / "palette-wall2.json").write_text(json.dumps({
    "count": len(palette),
    "colours": ["#%02x%02x%02x" % c for c in palette],
    "source": "mediancut 64 on strip: round-1 finals floor-1 + floor-2 (sandy refs) + raw-wall-2 prefit x2 (white/grey limestone sprite, double-weighted)",
}, indent=1))
strip.save(HERE / "palette-wall2-strip.png")

def nearest(px, cache):
    if px in cache: return cache[px]
    best = min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)
    cache[px] = best; return best

mask = Image.new("L", (74, 74), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, 73, 73], radius=9, fill=255)

cache = {}
out = Image.new("RGBA", (74, 74), (0, 0, 0, 0))
out.putdata([(*nearest((r, g, b), cache), 255) for (r, g, b, a) in prefit.getdata()])
out.putalpha(mask)
out.save(HERE / "wall.png")

big = Image.new("RGBA", (296, 296), (0, 0, 0, 255))
scaled = out.resize((296, 296), Image.NEAREST)
big.paste(scaled, (0, 0), scaled)
big.convert("RGB").save(HERE / "wall-on-black-4x.png")

data = list(out.getdata())
whites = [p[:3] for p in data if p[3] > 0 and sum(p[:3]) / 3 > 180]
sands = [p[:3] for p in data if p[3] > 0 and 90 < sum(p[:3]) / 3 < 180]
results = {
    "final_path": str(HERE / "wall.png"),
    "final_size": list(out.size),
    "alpha_extrema": list(out.getchannel("A").getextrema()),
    "colour_count_opaque_rgb": len(set(p[:3] for p in data if p[3] > 0)),
    "transparent_px": sum(1 for p in data if p[3] == 0),
    "semi_transparent_px": sum(1 for p in data if 0 < p[3] < 255),
    "preview": "wall-on-black-4x.png",
    "attempt": 2,
    "raw": "raw-wall-2.png",
    "preserved_attempt1": ["wall-attempt1.png", "wall-on-black-4x-attempt1.png", "raw-wall-attempt1.png"],
    "near_white_px_luminance_gt180": len(whites),
    "sand_px_luminance_90_180": len(sands),
}
(HERE / "wall-2-post-results.json").write_text(json.dumps({
    "palette_source": "palette-wall2.json (mediancut 64, refs+sprite, extended whites/greys)",
    "palette_count": len(palette),
    "variants": {"wall": results},
}, indent=1))
print(json.dumps(results, indent=1))
