import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
SLUGS = ["floor-3", "floor-4", "stairs", "wall"]

def hex2rgb(h):
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

# Strict family palette: reuse round-1 palette64.json verbatim (63 colours, <=64).
paldata = json.loads((HERE / "palette64.json").read_text())
palette = [hex2rgb(h) for h in paldata["colours"]]
assert len(palette) <= 64, len(palette)
print(f"round-1 palette colours: {len(palette)}")

def nearest(px, cache):
    if px in cache: return cache[px]
    best = min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)
    cache[px] = best; return best

def rounded_mask(radius):
    m = Image.new("L", (74, 74), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 73, 73], radius=radius, fill=255)
    return m

mask = rounded_mask(9)  # same rounded slab as round 1
results = {}
for s in SLUGS:
    raw = Image.open(HERE / f"raw-{s}.png").convert("RGBA"); raw.load()
    prefit = raw.resize((74, 74), Image.NEAREST)
    cache = {}
    out = Image.new("RGBA", (74, 74), (0, 0, 0, 0))
    out.putdata([(*nearest((r, g, b), cache), 255) for (r, g, b, a) in prefit.getdata()])
    out.putalpha(mask)
    dest = HERE / f"{s}.png"
    out.save(dest)
    # preview composite: 4x NEAREST on pure black
    big = Image.new("RGBA", (74 * 4, 74 * 4), (0, 0, 0, 255))
    scaled = out.resize((74 * 4, 74 * 4), Image.NEAREST)
    big.paste(scaled, (0, 0), scaled)
    big.convert("RGB").save(HERE / f"{s}-on-black-4x.png")
    data = list(out.getdata())
    results[s] = {
        "final_path": str(dest),
        "final_size": list(out.size),
        "alpha_extrema": list(out.getchannel("A").getextrema()),
        "colour_count_opaque_rgb": len(set(p[:3] for p in data if p[3] > 0)),
        "transparent_px": sum(1 for p in data if p[3] == 0),
        "semi_transparent_px": sum(1 for p in data if 0 < p[3] < 255),
        "preview": f"{s}-on-black-4x.png",
    }
    print(s, out.size, "opaqueRGB", results[s]["colour_count_opaque_rgb"],
          "transparent_px", results[s]["transparent_px"], "semi", results[s]["semi_transparent_px"])
(HERE / "post-results-round2.json").write_text(json.dumps({
    "palette_source": "palette64.json (round-1, verbatim)",
    "palette_count": len(palette),
    "variants": results,
}, indent=1))
print(json.dumps(results, indent=1))
