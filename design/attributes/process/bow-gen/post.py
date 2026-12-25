import pathlib, json
from PIL import Image

BASE = pathlib.Path("design/monsters/successors/attrs")
ORIG = pathlib.Path("design/attributes")
RAW = BASE / "raw-range-v2.png"
PREV = BASE / "range.png"
FINAL = BASE / "range-v2.png"
TARGET = (50, 36)

def trimfit(im, target):
    im = im.convert("RGBA")
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            if px[x, y][3] <= 10: px[x, y] = (0, 0, 0, 0)
    bbox = im.getchannel("A").getbbox()
    if bbox: im = im.crop(bbox)
    tw, th = target
    s = min(tw / im.width, th / im.height)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    small = im.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.alpha_composite(small, ((tw - nw) // 2, (th - nh) // 2))
    return canvas

unmapped = trimfit(Image.open(RAW), TARGET)

# Shared palette <=64: originals attributes x1 (skip near-black HUD bg, as prior attrs post)
# + previous bow generation opaque x3 + this raw (trim-fitted) opaque x3
pixels = []
orig_files = sorted(ORIG.glob("*.png"))
for p in orig_files:
    o = Image.open(p).convert("RGB")
    for r, g, b in o.getdata():
        if max(r, g, b) >= 30:
            pixels.append((r, g, b))
n_orig = len(pixels)
prev = Image.open(PREV).convert("RGBA")
prev_px = [p[:3] for p in prev.getdata() if p[3] > 10]
pixels.extend(prev_px * 3)
raw_px = [p[:3] for p in unmapped.getdata() if p[3] > 10]
pixels.extend(raw_px * 3)
print(f"palette pixels: originals({len(orig_files)} files)={n_orig} prevbow x3={len(prev_px)*3} raw x3={len(raw_px)*3} total={len(pixels)}")

strip = Image.new("RGB", (len(pixels), 1)); strip.putdata(pixels)
palette_img = strip.quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE)

alpha = unmapped.getchannel("A")
q = unmapped.convert("RGB").quantize(palette=palette_img, dither=Image.NONE).convert("RGB")
out = q.convert("RGBA"); out.putalpha(alpha)
px = out.load(); w, h = out.size
for y in range(h):
    for x in range(w):
        if px[x, y][3] <= 10: px[x, y] = (0, 0, 0, 0)
out.save(FINAL)

cols = {px[x, y][:3] for y in range(h) for x in range(w) if px[x, y][3] > 10}
# verify by reopening
chk = Image.open(FINAL).convert("RGBA")
chk_px = list(chk.getdata())
report = {
    "raw": str(RAW), "prev_bow": str(PREV), "final": str(FINAL),
    "raw_size": list(Image.open(RAW).size),
    "final_size": list(chk.size), "mode": chk.mode,
    "alpha_extrema": list(chk.getchannel("A").getextrema()),
    "opaque_colours": len(cols),
    "colours_reopened": len({p[:3] for p in chk_px if p[3] > 10}),
    "palette_colours": 64,
    "palette_source_pixels": {"originals_attributes": n_orig, "prev_bow_x3": len(prev_px)*3, "raw_trimfit_x3": len(raw_px)*3},
    "transparent_pixels_alpha0": sum(1 for p in chk_px if p[3] == 0),
    "semi_pixels_1_254": sum(1 for p in chk_px if 0 < p[3] < 255),
}
print(json.dumps(report, indent=1))
pathlib.Path("design/attributes/process/bow-gen/post-report.json").write_text(json.dumps(report, indent=1))

# composite on black 6x NEAREST
bg = Image.new("RGBA", chk.size, (0, 0, 0, 255)); bg.alpha_composite(chk)
big = bg.resize((chk.width * 6, chk.height * 6), Image.NEAREST).convert("RGB")
big.save("design/attributes/process/bow-gen/range-v2-on-black.png")
print("on-black saved", big.size)
