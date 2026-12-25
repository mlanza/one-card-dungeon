import json, pathlib, sys
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors2")
ANCHOR=OUTDIR/"bfloor-sample2.png"  # old Sample 2 final: palette anchor
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im

choice={}
for a in sys.argv[1:]:
    k,v=a.split(":"); choice[k]=v
raws={}; smalls={}
for n in ["1","2","3"]:
    att=choice.get(n,"1")
    suffix="" if att=="1" else f"-{att}"
    rp=OUTDIR/f"raw-bfloor2-sample{n}{suffix}.png"
    if not rp.exists():
        print(f"MISSING {rp}"); sys.exit(1)
    raws[n]=rp; smalls[n]=load(rp).resize((74,74),Image.NEAREST)
    print(f"sample{n} attempt={att} raw={rp}")

anchor=load(ANCHOR)
# Shared palette <=64, anchored on old Sample 2's palette (weighted x2) via median cut
# on the combined strip [anchor, anchor, new1, new2, new3].
sources=[("anchor-old-sample2",anchor),("anchor-old-sample2",anchor),
         ("new1",smalls["1"]),("new2",smalls["2"]),("new3",smalls["3"])]
W=74*len(sources); combined=Image.new("RGB",(W,74))
for i,(_,im) in enumerate(sources): combined.paste(im,(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
used=sorted(set(q.getdata())); palette=[full[i] for i in used]
print(f"palette colours used: {len(palette)} (<=64: {len(palette)<=64})")
(WORK/"palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],
    "sources":[n for n,_ in sources],"anchor":str(ANCHOR),"choice":choice},indent=1))

def nearest(px,cache):
    if px in cache: return cache[px]
    best=None; bd=1e18
    for c in palette:
        d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
        if d<bd: bd=d; best=c
    cache[px]=best; return best

results={}
for n in ["1","2","3"]:
    cache={}
    out=Image.new("RGB",(74,74))
    out.putdata([nearest(px,cache) for px in smalls[n].getdata()])
    colours=len(set(out.getdata()))
    dest=OUTDIR/f"bfloor2-sample{n}.png"; out.save(dest)
    chk=load(dest); assert chk.size==(74,74), chk.size
    px=list(chk.getdata())
    meanlum=sum(0.299*r+0.587*g+0.114*b for r,g,b in px)/len(px)
    greenish=sum(1 for r,g,b in px if g>r+8 and g>=b and g>40)/len(px)
    brownish=sum(1 for r,g,b in px if r>g+15 and g>b+5 and r>60)/len(px)
    results[n]={"raw_path":str(raws[n]),"final_path":str(dest),"final_size":list(chk.size),"colour_count_final":colours,
                "palette_count":len(palette),"mean_luminance":round(meanlum,2),"greenish_share":round(greenish,4),
                "brownish_share":round(brownish,4),"attempt":choice.get(n,"1")}
    print(f"sample{n} final {dest} colours={colours} meanlum={meanlum:.1f} greenish={greenish:.3f} brownish={brownish:.3f}")
    S=74*4
    sheet=Image.new("RGB",(S+16,S+16),(0,0,0)); sheet.paste(chk.resize((S,S),Image.NEAREST),(8,8))
    sheet.save(WORK/f"bfloor2-sample{n}-4x-on-black.png")

# anchor diagnostic (old sample 2, for mold-share comparison) - not a deliverable
apk=list(anchor.getdata())
results["_anchor_old_sample2"]={"mean_luminance":round(sum(0.299*r+0.587*g+0.114*b for r,g,b in apk)/len(apk),2),
    "greenish_share":round(sum(1 for r,g,b in apk if g>r+8 and g>=b and g>40)/len(apk),4),
    "brownish_share":round(sum(1 for r,g,b in apk if r>g+15 and g>b+5 and r>60)/len(apk),4)}
# combined 4x contact sheet: [old sample2 | new1 new2 new3]
S=74*4
sheet=Image.new("RGB",(4*S+40,S+16),(0,0,0))
sheet.paste(anchor.resize((S,S),Image.NEAREST),(8,8))
for i,n in enumerate(["1","2","3"]):
    im=load(OUTDIR/f"bfloor2-sample{n}.png")
    sheet.paste(im.resize((S,S),Image.NEAREST),(16+S+i*(S+8),8))
sheet.save(WORK/"bfloor2-samples-4x-contact.png")
results["_palette_count"]=len(palette); results["_choice"]=choice
(WORK/"post-results.json").write_text(json.dumps(results,indent=1))
print("saved checks to",WORK)
print(json.dumps(results,indent=1))
