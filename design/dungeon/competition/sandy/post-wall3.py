import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent

def load(p):
    im = Image.open(p).convert("RGBA"); im.load(); return im

def hex2rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def is_white(px):
    r, g, b = px[:3]
    return (max(r, g, b) - min(r, g, b) <= 42) and (sum(px[:3]) / 3 >= 135)

# --- restricted sandy palette: exactly the round-1 palette64 tones used by floor-1 ---
round1 = [hex2rgb(h) for h in json.loads((HERE / "palette64.json").read_text())["colours"]]
round1_set = set(round1)
floor1 = load(HERE / "floor-1.png")
sandy_palette = sorted(set(p[:3] for p in floor1.getdata() if p[3] > 0))
assert set(sandy_palette) <= round1_set, "floor-1 colours must be a subset of round-1 palette"
print(f"sandy palette (round-1 tones used in floor-1): {len(sandy_palette)}")

# --- extended whites/greys palette for columns only, mediancut 16 on sprite whites ---
prefit = load(HERE / "raw-wall-3.png").resize((74, 74), Image.NEAREST)
white_px = [p[:3] for p in prefit.getdata() if is_white(p)]
print(f"white/grey candidate px in prefit: {len(white_px)}")
strip = Image.new("RGB", (256, 256))
strip.putdata([white_px[i % len(white_px)] for i in range(256 * 256)])
q = strip.quantize(colors=16, method=Image.MEDIANCUT)
pal = q.getpalette()
white_palette = [tuple(pal[i * 3:i * 3 + 3]) for i in range(16)]
white_palette = [white_palette[i] for i in sorted(set(q.getdata()))]
print(f"extended white/grey palette: {len(white_palette)}")
for c in white_palette: print("#%02x%02x%02x" % c)

combined = sandy_palette + [c for c in white_palette if c not in sandy_palette]
assert len(combined) <= 64, len(combined)
(HERE / "palette-wall3.json").write_text(json.dumps({
    "count": len(combined),
    "colours": ["#%02x%02x%02x" % c for c in combined],
    "sandy_count": len(sandy_palette),
    "sandy_source": "round-1 palette64.json tones used in floor-1.png (restricted mapping for ground pixels)",
    "white_count": len(white_palette),
    "white_source": "mediancut 16 on white/grey-classified pixels of raw-wall-3 prefit (columns only)",
    "source": "refs (wall-attempt2 composition + floor-1 colour anchor) + sprite raw-wall-3",
}, indent=1))

def nearest(px, palette, cache):
    key = (px, id(palette))
    if key in cache: return cache[key]
    best = min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)
    cache[key] = best; return best

mask = Image.new("L", (74, 74), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, 73, 73], radius=9, fill=255)

cache = {}
out = Image.new("RGBA", (74, 74), (0, 0, 0, 0))
out.putdata([(*nearest(p[:3], white_palette if is_white(p) else sandy_palette, cache), 255) for p in prefit.getdata()])
out.putalpha(mask)
out.save(HERE / "wall.png")

big = Image.new("RGBA", (296, 296), (0, 0, 0, 255))
scaled = out.resize((296, 296), Image.NEAREST)
big.paste(scaled, (0, 0), scaled)
big.convert("RGB").save(HERE / "wall-on-black-4x.png")

def mean_ground(im):
    px = [p[:3] for p in im.getdata() if p[3] > 0 and not is_white(p)]
    n = len(px)
    mean = tuple(round(sum(p[i] for p in px) / n, 2) for i in range(3))
    return {"n_px": n, "mean_rgb": mean, "mean_luminance": round(sum(mean) / 3, 2),
            "mean_hex": "#%02x%02x%02x" % tuple(int(round(v)) for v in mean)}

def mad(a, b):
    return round(sum(abs(a["mean_rgb"][i] - b["mean_rgb"][i]) for i in range(3)) / 3, 2)

floor1_g = mean_ground(floor1)
attempt2_g = mean_ground(load(HERE / "wall-attempt2.png"))
wall3_g = mean_ground(out)
white_g = {"n_px": sum(1 for p in out.getdata() if p[3] > 0 and is_white(p))}

data = list(out.getdata())
results = {
    "final_path": str(HERE / "wall.png"),
    "final_size": list(out.size),
    "alpha_extrema": list(out.getchannel("A").getextrema()),
    "colour_count_opaque_rgb": len(set(p[:3] for p in data if p[3] > 0)),
    "palette_count": len(combined),
    "sandy_palette_count": len(sandy_palette),
    "white_palette_count": len(white_palette),
    "transparent_px": sum(1 for p in data if p[3] == 0),
    "semi_transparent_px": sum(1 for p in data if 0 < p[3] < 255),
    "preview": "wall-on-black-4x.png",
    "attempt": 3,
    "raw": "raw-wall-3.png",
    "preserved_attempt2": ["wall-attempt2.png", "wall-on-black-4x-attempt2.png", "raw-wall-attempt2.png"],
    "colour_match": {
        "floor_1_ground": floor1_g,
        "wall_attempt2_ground": attempt2_g,
        "wall_attempt3_ground": wall3_g,
        "wall_attempt3_white_px": white_g["n_px"],
        "mean_abs_channel_diff_attempt3_vs_floor1": mad(wall3_g, floor1_g),
        "mean_abs_channel_diff_attempt2_vs_floor1": mad(attempt2_g, floor1_g),
        "note": "ground = opaque non-white pixels (white test: max-min<=42 and mean>=135); new wall ground is force-mapped onto floor-1's round-1 sandy tones, so its mean is anchored to floor-1 by construction",
    },
}
(HERE / "wall-3-post-results.json").write_text(json.dumps({
    "palette_source": "palette-wall3.json (restricted: sandy=round-1 tones from floor-1, whites/greys extended for columns, total <=64)",
    "palette_count": len(combined),
    "variants": {"wall": results},
}, indent=1))
print(json.dumps(results, indent=1))
