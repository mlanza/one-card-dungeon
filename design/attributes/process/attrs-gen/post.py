import pathlib, json
from PIL import Image

ICONS = {
 "health":  ("health", [35,34]),
 "range":   ("bow",    [50,36]),
 "defense": ("shield", [42,43]),
 "attack":  ("sword",  [47,39]),
 "speed":   ("boots",  [53,40]),
}
BASE = pathlib.Path("design/monsters/successors/attrs")
ORIG = pathlib.Path("design/attributes")

def trimfit(im, target):
    im = im.convert("RGBA")
    # zero alpha<=10 (rgb preserved where alpha>10)
    px = im.load()
    w,h = im.size
    for y in range(h):
        for x in range(w):
            r,g,b,a = px[x,y]
            if a <= 10: px[x,y] = (0,0,0,0)
    bbox = im.getchannel("A").getbbox()  # alpha>0 after zeroing <=10? semi edges >10 remain; bbox of >0 includes 1..10? zeroed so fine, but >0 == >10 now
    if bbox: im = im.crop(bbox)
    tw,th = target
    s = min(tw/im.width, th/im.height)
    nw,nh = max(1,round(im.width*s)), max(1,round(im.height*s))
    small = im.resize((nw,nh), Image.NEAREST)
    canvas = Image.new("RGBA",(tw,th),(0,0,0,0))
    canvas.alpha_composite(small, ((tw-nw)//2,(th-nh)//2))
    return canvas

# 1. unmapped finals
unmapped = {}
raw_used = {}
for name,(ref,target) in ICONS.items():
    rawp = BASE / f"raw-{name}.png"
    for suf in ("-4","-2"):
        cand = BASE / f"raw-{name}{suf}.png"
        if cand.exists(): rawp = cand; break
    raw_used[name] = str(rawp)
    unmapped[name] = trimfit(Image.open(rawp), target)

# 2. shared palette: originals (excluding near-black UI background) x1 + generations x3 (reserve accents)
pixels = []
for name,(ref,target) in ICONS.items():
    o = Image.open(ORIG / f"{ref}.png").convert("RGB")
    for r,g,b in o.getdata():
        if max(r,g,b) >= 30:  # skip black/purple-dark HUD background
            pixels.append((r,g,b))
for name in ICONS:
    im = unmapped[name]
    gen_px = [p[:3] for p in im.getdata() if p[3] > 10]
    pixels.extend(gen_px*3)

strip = Image.new("RGB",(len(pixels),1))
strip.putdata(pixels)
palette_img = strip.quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE)
pal_colors = palette_img.getpalette()[:64*3]
print(f"palette source pixels={len(pixels)}")

# 3. map each final, preserve alpha
report = {}
union = set()
for name,(ref,target) in ICONS.items():
    im = unmapped[name]
    alpha = im.getchannel("A")
    rgb = im.convert("RGB")
    q = rgb.quantize(palette=palette_img, dither=Image.NONE).convert("RGB")
    out = q.convert("RGBA")
    out.putalpha(alpha)
    # re-zero alpha<=10 (already) and clear rgb
    px = out.load(); w,h = out.size
    for y in range(h):
        for x in range(w):
            r,g,b,a = px[x,y]
            if a <= 10: px[x,y] = (0,0,0,0)
    p = BASE / f"{name}.png"
    out.save(p)
    cols = {px[x,y][:3] for y in range(h) for x in range(w) if px[x,y][3] > 10}
    union |= cols
    report[name] = {"raw": raw_used[name], "final": str(p), "size": list(out.size),
                    "alpha_extrema": list(out.getchannel("A").getextrema()),
                    "opaque_colours": len(cols), "target": target}
    print(name, out.size, "colours", len(cols), "alpha", report[name]["alpha_extrema"])

print("UNION opaque colours across finals:", len(union))
report["_union_colours"] = len(union)
report["_palette_colours"] = 64
pathlib.Path("design/attributes/process/attrs-gen/post-report.json").write_text(json.dumps(report,indent=1))

# 4. contact sheet: originals vs finals, 4x NEAREST on black
cell_w = 53*4; cell_h = 43*4; pad=8; label_h=14
sheet = Image.new("RGB", (pad*3 + cell_w*2, pad + (cell_h+label_h)*5 + pad), (20,20,20))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
y = pad
for name,(ref,target) in ICONS.items():
    orig = Image.open(ORIG / f"{ref}.png").convert("RGB")
    fin  = Image.open(BASE / f"{name}.png").convert("RGBA")
    for i,im in enumerate([orig,fin]):
        x = pad + i*(cell_w+pad)
        cell = Image.new("RGBA",(cell_w,cell_h),(0,0,0,255))
        big = im.convert("RGBA").resize((im.width*4, im.height*4), Image.NEAREST)
        cell.paste(big, ((cell_w-big.width)//2,(cell_h-big.height)//2), big)
        sheet.paste(cell.convert("RGB"),(x,y))
    d.text((pad, y+cell_h+2), f"{name}: original (left) vs {name} (right)", fill=(255,255,120))
    y += cell_h+label_h
sheet.save("design/attributes/process/attrs-gen/contact.png")
print("contact saved", sheet.size)
