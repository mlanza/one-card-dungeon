import json, pathlib
from PIL import Image, ImageDraw

OUTDIR=pathlib.Path("design/monsters/successors/tiles2")
WORK=pathlib.Path("design/dungeon/process/tiles2-gen")
SLUGS=["cobblestone","spiral-stairs","boulder-wall"]
ORIG={"cobblestone":"plain-a","spiral-stairs":"stairs","boulder-wall":"brick-wall"}

def load_rgba(p): 
    im=Image.open(p).convert("RGBA"); im.load(); return im
def load_rgb(p):
    im=Image.open(p).convert("RGB"); im.load(); return im

# --- pre-fit generated to 74 (NEAREST) per spec, before palette mapping ---
def fit_fill(raw):  # raw RGBA -> 74x74
    return raw.resize((74,74), Image.NEAREST)

def fit_trim(raw):  # trim alpha>10, fit preserving aspect centred in 74x74 transparent
    a=raw.getchannel("A")
    bbox=a.point(lambda v: 255 if v>10 else 0).getbbox()
    print("spiral trim bbox", bbox, "from", raw.size)
    cropped=raw.crop(bbox)
    w,h=cropped.size
    scale=min(74/w,74/h)
    nw=max(1,round(w*scale)); nh=max(1,round(h*nh) if False else round(h*scale))
    resized=cropped.resize((nw,nh), Image.NEAREST)
    canvas=Image.new("RGBA",(74,74),(0,0,0,0))
    canvas.paste(resized, ((74-nw)//2,(74-nh)//2), resized)
    print(f"spiral fitted {nw}x{nh} scale={scale:.4f}")
    return canvas

prefit={}
prefit["cobblestone"]=fit_fill(load_rgba(OUTDIR/"raw-cobblestone.png"))
prefit["boulder-wall"]=fit_fill(load_rgba(OUTDIR/"raw-boulder-wall.png"))
prefit["spiral-stairs"]=fit_trim(load_rgba(OUTDIR/"raw-spiral-stairs.png"))

origs={s: load_rgb(f"design/dungeon/originals/{ORIG[s]}.png") for s in SLUGS}

# --- shared palette <=64 from 3 reference crops + 3 generated sprites ---
# Strip: orig cobb, orig stairs, orig boulder, gen cobb, gen spiral, gen boulder (74 each, 444x74)
# For gen spiral transparent pixels, substitute corresponding stairs-original pixel so
# meaningless transparent RGB (0,0,0) does not enter the quantizer.
strip=Image.new("RGB",(74*6,74))
for i,s in enumerate(SLUGS):
    strip.paste(origs[s],(i*74,0))
for j,s in enumerate(SLUGS):
    idx=3+j
    g=prefit[s].copy()
    if s=="spiral-stairs":
        # replace alpha==0 pixels with stairs original RGB
        gp=g.load(); op=origs[s].load()
        for y in range(74):
            for x in range(74):
                if gp[x,y][3]==0:
                    r,gg,b=op[x,y]; gp[x,y]=(r,gg,b,255)
    strip.paste(g.convert("RGB"),(idx*74,0))
q=strip.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette()
palette=[tuple(pal[i*3:i*3+3]) for i in range(64)]
used=sorted(set(q.getdata()))
palette=[palette[i] for i in used]
print(f"palette colours used: {len(palette)}")
for c in palette: print("#%02x%02x%02x"%c)
(WORK/"palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],
    "source":"mediancut 64 on strip: 3 originals (plain-a,stairs,brick-wall) + 3 generated prefit 74 sprites; spiral transparent px substituted with stairs-original px"},indent=1))
strip.save(WORK/"palette-strip.png")

def nearest(px, cache):
    if px in cache: return cache[px]
    best=None; bd=1e18
    for c in palette:
        d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
        if d<bd: bd=d; best=c
    cache[px]=best; return best

def rounded_mask(radius):
    m=Image.new("L",(74,74),0)
    d=ImageDraw.Draw(m)
    d.rounded_rectangle([0,0,73,73], radius=radius, fill=255)
    return m

results={}
for s in SLUGS:
    g=prefit[s]
    cache={}
    out=Image.new("RGBA",(74,74),(0,0,0,0))
    src=list(g.getdata()); pix=[]
    for (r,gg,b,a) in src:
        if a==0:
            pix.append((0,0,0,0))
        else:
            nr,ng,nb=nearest((r,gg,b),cache)
            # spiral raw alpha never reaches 255 (max 254, interior ~251-253):
            # binarise at the same >10 threshold used for trimming so the
            # overlay piece is opaque where drawn, transparent elsewhere.
            aa=255 if (s=="spiral-stairs" and a>10) else a
            if s=="spiral-stairs" and a<=10:
                pix.append((0,0,0,0))
            else:
                pix.append((nr,ng,nb,aa))
    out.putdata(pix)
    # masks
    if s=="cobblestone":
        out.putalpha(rounded_mask(9))
    elif s=="boulder-wall":
        out.putalpha(rounded_mask(6))
    # spiral: keep alpha as fitted
    dest=OUTDIR/f"{s}.png"
    out.save(dest)
    chk=load_rgba(dest)
    alpha_ext=chk.getchannel("A").getextrema()
    opaque_rgbs=set(p[:3] for p in chk.getdata() if p[3]>0)
    all_rgba=set(chk.getdata())
    transparent_px=sum(1 for p in chk.getdata() if p[3]==0)
    semi_px=sum(1 for p in chk.getdata() if 0<p[3]<255)
    results[s]={
        "final_path":str(dest),
        "final_size":list(chk.size),
        "alpha_extrema":list(alpha_ext),
        "colour_count_opaque_rgb":len(opaque_rgbs),
        "colour_count_rgba_distinct":len(all_rgba),
        "transparent_px":transparent_px,
        "semi_transparent_px":semi_px,
        "orig":{"file":ORIG[s],"colours_rgb":len(set(origs[s].getdata()))},
    }
    print(s, chk.size, "alpha",alpha_ext, "opaqueRGB",len(opaque_rgbs),"RGBA",len(all_rgba),"transparent_px",transparent_px,"semi",semi_px,dest)

(WORK/"post-results.json").write_text(json.dumps({"palette_count":len(palette),"variants":results},indent=1))

# contact sheet: row1 originals, row2 finals, 3x NEAREST, dark neutral bg so transparency shows
SCALE=3; S=74*SCALE; GAP=12; PAD=16
W=PAD*2+GAP*2+3*S; H=PAD*2+GAP+S*2
sheet=Image.new("RGB",(W,H),(32,32,32))
for i,s in enumerate(SLUGS):
    x=PAD+i*(S+GAP)
    sheet.paste(origs[s].resize((S,S),Image.NEAREST),(x,PAD))
    fin=load_rgba(OUTDIR/f"{s}.png")
    big=fin.resize((S,S),Image.NEAREST)
    sheet.paste(big,(x,PAD+S+GAP),big)
sheet.save(WORK/"contact.png")
print("contact",sheet.size,str(WORK/"contact.png"))
