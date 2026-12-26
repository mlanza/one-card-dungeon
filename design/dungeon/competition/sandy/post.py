import json, pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
SLUGS = ["floor-1", "floor-2"]
REF_FILES = ["design/dungeon/originals/plain-a.png", "design/dungeon/successors/tiles/plain-a.png"]

def load_rgba(p):
    im = Image.open(p).convert("RGBA"); im.load(); return im
def load_rgb(p):
    im = Image.open(p).convert("RGB"); im.load(); return im

# --- pre-fit generated to 74x74 NEAREST, before palette mapping (proven recipe) ---
prefit = {s: load_rgba(HERE / f"raw-{s}.png").resize((74, 74), Image.NEAREST) for s in SLUGS}
refs = [load_rgb(p) for p in REF_FILES]

# --- shared palette <=64: mediancut on strip of 2 refs + 2 generated prefits ---
strip = Image.new("RGB", (74 * 4, 74))
for i, r in enumerate(refs):
    strip.paste(r.resize((74, 74), Image.NEAREST), (i * 74, 0))
for j, s in enumerate(SLUGS):
    strip.paste(prefit[s].convert("RGB"), ((2 + j) * 74, 0))
q = strip.quantize(colors=64, method=Image.MEDIANCUT)
pal = q.getpalette()
palette = [tuple(pal[i * 3:i * 3 + 3]) for i in range(64)]
palette = [palette[i] for i in sorted(set(q.getdata()))]
print(f"palette colours used: {len(palette)}")
for c in palette: print("#%02x%02x%02x" % c)
(HERE / "palette64.json").write_text(json.dumps({
    "count": len(palette),
    "colours": ["#%02x%02x%02x" % c for c in palette],
    "source": "mediancut 64 on strip: originals/plain-a + successors/tiles/plain-a + generated raw-floor-1 + raw-floor-2 prefits (74x74 NEAREST)",
}, indent=1))
strip.save(HERE / "palette-strip.png")

def nearest(px, cache):
    if px in cache: return cache[px]
    best = min(palette, key=lambda c: (px[0]-c[0])**2 + (px[1]-c[1])**2 + (px[2]-c[2])**2)
    cache[px] = best; return best

def rounded_mask(radius):
    m = Image.new("L", (74, 74), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 73, 73], radius=radius, fill=255)
    return m

mask = rounded_mask(9)  # transparent outside the rounded slab
results = {}
for s in SLUGS:
    cache = {}
    out = Image.new("RGBA", (74, 74), (0, 0, 0, 0))
    pix = []
    for (r, g, b, a) in prefit[s].getdata():
        nr, ng, nb = nearest((r, g, b), cache)
        pix.append((nr, ng, nb, 255))
    out.putdata(pix)
    out.putalpha(mask)
    dest = HERE / f"{s}.png"
    out.save(dest)
    # preview composite: 4x NEAREST on pure black
    big = Image.new("RGBA", (74 * 4, 74 * 4), (0, 0, 0, 255))
    scaled = out.resize((74 * 4, 74 * 4), Image.NEAREST)
    big.paste(scaled, (0, 0), scaled)
    big.convert("RGB").save(HERE / f"{s}-on-black-4x.png")
    chk = load_rgba(dest)
    opaque = [p[:3] for p in chk.getdata() if p[3] > 0]
    results[s] = {
        "final_path": str(dest),
        "final_size": list(chk.size),
        "alpha_extrema": list(chk.getchannel("A").getextrema()),
        "colour_count_opaque_rgb": len(set(opaque)),
        "transparent_px": sum(1 for p in chk.getdata() if p[3] == 0),
        "semi_transparent_px": sum(1 for p in chk.getdata() if 0 < p[3] < 255),
        "preview": f"{s}-on-black-4x.png",
    }
    print(s, chk.size, "opaqueRGB", results[s]["colour_count_opaque_rgb"],
          "transparent_px", results[s]["transparent_px"], "semi", results[s]["semi_transparent_px"])
(HERE / "post-results.json").write_text(json.dumps({"palette_count": len(palette), "variants": results}, indent=1))
print(json.dumps(results, indent=1))
