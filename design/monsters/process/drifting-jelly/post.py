import json, pathlib, math
from collections import Counter
from PIL import Image

RAW="design/monsters/successors/raw-drifting-jelly.png"
OUT="design/monsters/successors/drifting-jelly-sprite.png"
REFS=[
 "design/monsters/successors/lizard-man-sprite.png",
 "design/monsters/successors/beholder-sprite.png",
 "design/monsters/process/drifting-jelly/ref-spider-upright.png",
]
W,H=56,62
ALPHA_FLOOR=10

# --- raw trim + fit first (so generated-sprite colours are at final scale) ---
im=Image.open(RAW).convert("RGBA")
raw_alpha=im.getchannel("A").getextrema()
print("RAW",im.size,im.mode,"alpha extrema",raw_alpha)
mask=im.getchannel("A").point(lambda v: 255 if v>ALPHA_FLOOR else 0)
bbox=mask.getbbox()
print("trim bbox (alpha>10):",bbox,"size",(bbox[2]-bbox[0],bbox[3]-bbox[1]))
trimmed=im.crop(bbox)
tw,th=trimmed.size
scale=min(W/tw, H/th)
nw=max(1,round(tw*scale)); nh=max(1,round(th*scale))
print(f"fit scale={scale:.5f} -> {nw}x{nh} into {W}x{H}")
resized=trimmed.resize((nw,nh), Image.NEAREST)
canvas=Image.new("RGBA",(W,H),(0,0,0,0))
canvas.alpha_composite(resized, ((W-nw)//2,(H-nh)//2))
canvas_alpha=canvas.getchannel("A").getextrema()
print("resized-canvas alpha extrema",canvas_alpha)

# --- palette pixels: references + generated sprite (resized canvas) ---
pixels=[]
ref_counts={}
for p in REFS:
    rim=Image.open(p).convert("RGBA")
    print("REF",p,rim.size,rim.mode,"alpha",rim.getchannel("A").getextrema())
    n=0
    for r,g,b,a in rim.getdata():
        if a<=ALPHA_FLOOR: continue
        if (r,g,b)==(0,0,0): continue
        # spider.png is RGB (no alpha) on a near-black backing: drop near-black backing pixels
        if "spider" in p and r<16 and g<16 and b<16: continue
        pixels.append((r,g,b)); n+=1
    ref_counts[p]=n
    print("  kept pixels",n)
gen_pixels=[]
for r,g,b,a in canvas.getdata():
    if a<=ALPHA_FLOOR: continue
    gen_pixels.append((r,g,b))
pixels.extend(gen_pixels)
print("generated resized opaque pixels:",len(gen_pixels),"combined:",len(pixels),"unique:",len(set(pixels)))

# glow colours in the generated sprite: saturated orange/gold (the eye-ray spark)
glow_counter=Counter(c for c in gen_pixels if c[0]>180 and c[1]>70 and c[2]<100 and c[0]>c[1]>c[2])
print("glow candidates (top):",glow_counter.most_common(10))

# quantize combined to 62, reserving up to 2 slots for exact glow colours if not already represented
TARGET_Q=62
w=256; h=math.ceil(len(pixels)/w)
pack=Image.new("RGB",(w,h),(0,0,0))
pack.putdata(pixels+[(0,0,0)]*(w*h-len(pixels)))
q=pack.quantize(colors=TARGET_Q, method=Image.MEDIANCUT)
pal=q.getpalette()
palette=[]; seen=set()
for i in range(TARGET_Q):
    c=tuple(pal[i*3:i*3+3])
    if c not in seen:
        seen.add(c); palette.append(c)
print("quantized palette colours:",len(palette))

def dist2(c1,c2): return sum((x-y)**2 for x,y in zip(c1,c2))

added_glow=[]
for c,count in glow_counter.most_common(20):
    if len(palette)>=64: break
    if all(dist2(c,p)>25**2 for p in palette):
        palette.append(c); added_glow.append(c)
        print("added explicit glow colour",c,"count",count)
print("palette total:",len(palette),"explicit glow added:",added_glow)
pathlib.Path("design/monsters/process/drifting-jelly/palette64.json").write_text(json.dumps([list(c) for c in palette],indent=1))

def nearest(r,g,b):
    best=None; bd=1<<60
    for pr,pg,pb in palette:
        d=(r-pr)**2+(g-pg)**2+(b-pb)**2
        if d<bd:
            bd=d; best=(pr,pg,pb)
            if bd==0: break
    return best

out=Image.new("RGBA",(W,H),(0,0,0,0))
used=set(); data=[]
for r,g,b,a in canvas.getdata():
    if a<=ALPHA_FLOOR:
        data.append((0,0,0,0))
    else:
        nr,ng,nb=nearest(r,g,b)
        used.add((nr,ng,nb))
        data.append((nr,ng,nb,a))
out.putdata(data)
out.save(OUT)
final_alpha=out.getchannel("A").getextrema()
print("FINAL",OUT,out.size,"alpha extrema",final_alpha,"palette colours used:",len(used))
print("used colours:",sorted(used))
# glow survival check: nearest palette colour to most-common glow colour, and its use count
glow_used=[c for c in used if c[0]>180 and c[1]>70 and c[2]<120 and c[0]>c[1]>c[2]]
print("glow-ish colours in final:",sorted(glow_used))

# --- composites on pure black, 4x NEAREST from final ---
bg=Image.new("RGBA",(W,H),(0,0,0,255))
comp=Image.alpha_composite(bg,out).convert("RGB")
big=comp.resize((W*4,H*4), Image.NEAREST)
big.save("design/monsters/process/drifting-jelly/final-on-black-4x.png")
print("saved design/monsters/process/drifting-jelly/final-on-black-4x.png", big.size)
# raw composite too (full + thumb already inspected; regenerate full here for record)
rawbg=Image.new("RGBA",im.size,(0,0,0,255))
rcomp=Image.alpha_composite(rawbg,im).convert("RGB")
rcomp.save("design/monsters/process/drifting-jelly/raw1-on-black-full.png")
rcomp.resize((512,512), Image.NEAREST).save("design/monsters/process/drifting-jelly/raw1-on-black-thumb.png")
print("saved raw composites")

info={"raw":RAW,"raw_size":list(im.size),"raw_mode":im.mode,"raw_alpha_extrema":raw_alpha,
 "trim_bbox":bbox,"trim_size":[tw,th],"fit_size":[nw,nh],"canvas_size":[W,H],
 "canvas_alpha_extrema":canvas_alpha,
 "refs":REFS,"ref_kept_pixels":ref_counts,"generated_resized_pixels":len(gen_pixels),
 "palette_total":len(palette),"explicit_glow_added":[list(c) for c in added_glow],
 "glow_candidates_top":[[list(c),n] for c,n in glow_counter.most_common(10)],
 "final":OUT,"final_size":list(out.size),"final_alpha_extrema":final_alpha,
 "final_colours_used":len(used),"final_glow_colours":[list(c) for c in sorted(glow_used)],
 "alpha_floor":ALPHA_FLOOR,
 "composite_4x":"design/monsters/process/drifting-jelly/final-on-black-4x.png",
 "raw_composite_full":"design/monsters/process/drifting-jelly/raw1-on-black-full.png",
 "raw_composite_thumb":"design/monsters/process/drifting-jelly/raw1-on-black-thumb.png"}
pathlib.Path("design/monsters/process/drifting-jelly/post-results.json").write_text(json.dumps(info,indent=1))
print(json.dumps(info,indent=1))
