import json, pathlib, math
from PIL import Image

RAW="design/monsters/successors/raw-chimera.png"
OUT="design/monsters/successors/chimera-sprite.png"
REFS=[
 "design/monsters/successors/lizard-man-sprite.png",
 "design/monsters/originals/dragon.png",
 "design/monsters/originals/troll.png",
]
ALPHA_FLOOR=10  # hazy stray alpha <=10 treated as transparent (documented)

# --- palette: quantize combined reference opaque non-black pixels to <=64 ---
pixels=[]
for p in REFS:
    im=Image.open(p).convert("RGBA")
    print("REF",p,im.size,im.mode,"alpha",im.getchannel("A").getextrema())
    for r,g,b,a in im.getdata():
        if a==0: continue
        if (r,g,b)==(0,0,0): continue
        pixels.append((r,g,b))
print("reference opaque non-black pixels:",len(pixels),"unique:",len(set(pixels)))
# pack into an image of exactly those pixels for quantize
w=256; h=math.ceil(len(pixels)/w)
pack=Image.new("RGB",(w,h),(0,0,0))
pack.putdata(pixels+[(0,0,0)]*(w*h-len(pixels)))
q=pack.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette()  # 768 entries
palette=[]
seen=set()
for i in range(64):
    c=tuple(pal[i*3:i*3+3])
    if c not in seen:
        seen.add(c); palette.append(c)
print("quantized palette colours:",len(palette))
pathlib.Path("design/monsters/process/chimera/palette64.json").write_text(json.dumps([list(c) for c in palette],indent=1))

def nearest(r,g,b):
    best=None; bd=1<<60
    for pr,pg,pb in palette:
        d=(r-pr)**2+(g-pg)**2+(b-pb)**2
        if d<bd:
            bd=d; best=(pr,pg,pb)
            if bd==0: break
    return best

# --- raw trim + fit ---
im=Image.open(RAW).convert("RGBA")
raw_alpha=im.getchannel("A").getextrema()
print("RAW",im.size,"alpha extrema",raw_alpha)
mask=im.getchannel("A").point(lambda v: 255 if v>ALPHA_FLOOR else 0)
bbox=mask.getbbox()
print("trim bbox (alpha>10):",bbox, "size", (bbox[2]-bbox[0], bbox[3]-bbox[1]))
trimmed=im.crop(bbox)
tw,th=trimmed.size
scale=min(72/tw, 60/th)
nw=max(1,round(tw*scale)); nh=max(1,round(th*scale))
print(f"fit scale={scale:.5f} -> {nw}x{nh}")
resized=trimmed.resize((nw,nh), Image.NEAREST)
canvas=Image.new("RGBA",(72,60),(0,0,0,0))
canvas.alpha_composite(resized, ((72-nw)//2,(60-nh)//2))

out=Image.new("RGBA",(72,60),(0,0,0,0))
used=set()
data=[]
for r,g,b,a in canvas.getdata():
    if a<=ALPHA_FLOOR:
        data.append((0,0,0,0))
    else:
        nr,ng,nb=nearest(r,g,b)
        used.add((nr,ng,nb))
        data.append((nr,ng,nb,a))
out.putdata(data)
out.save(OUT)
print("FINAL",OUT,out.size,"alpha extrema",out.getchannel("A").getextrema(),"palette colours used:",len(used))
print("used colours:",sorted(used))

# --- composites on pure black, 4x NEAREST ---
bg=Image.new("RGBA",(72,60),(0,0,0,255))
comp=Image.alpha_composite(bg,out).convert("RGB")
big=comp.resize((72*4,60*4), Image.NEAREST)
big.save("design/monsters/process/chimera/final-on-black-4x.png")
print("saved design/monsters/process/chimera/final-on-black-4x.png", big.size)
# also raw thumb on black at readable size (useful check, already made)
rawbg=Image.new("RGBA",im.size,(0,0,0,255))
rcomp=Image.alpha_composite(rawbg,im).convert("RGB")
rcomp.resize((640,512), Image.NEAREST).save("design/monsters/process/chimera/raw1-on-black-thumb.png")
print("saved raw thumb")

info={"raw":RAW,"raw_size":list(im.size),"raw_alpha_extrema":raw_alpha,"trim_bbox":bbox,"trim_size":[tw,th],
 "fit_size":[nw,nh],"final":OUT,"final_size":list(out.size),"final_alpha_extrema":out.getchannel("A").getextrema(),
 "palette64_size":len(palette),"final_colours_used":len(used),"alpha_floor":ALPHA_FLOOR,
 "composite_4x":"design/monsters/process/chimera/final-on-black-4x.png","raw_thumb":"design/monsters/process/chimera/raw1-on-black-thumb.png"}
pathlib.Path("design/monsters/process/chimera/post-results.json").write_text(json.dumps(info,indent=1))
print(json.dumps(info,indent=1))
