import json, pathlib, sys
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors3")
ANCHOR=OUTDIR/"bfloor2-sample2.png"  # round-2 Sample B = palette anchor (contract)
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im
choice={}
for a in sys.argv[1:]:
    k,v=a.split(":"); choice[k]=v
raws={}; smalls={}
for n in ["1","2","3"]:
    att=choice.get(n,"1")
    suffix="" if att=="1" else f"-{att}"
    rp=OUTDIR/f"raw-bfloor3-sample{n}{suffix}.png"
    if not rp.exists():
        print(f"MISSING {rp}"); sys.exit(1)
    raws[n]=rp; smalls[n]=load(rp).resize((74,74),Image.NEAREST)
    print(f"sample{n} attempt={att} raw={rp}")
anchor=load(ANCHOR)
sources=[("anchor-round2-sample2",anchor),("anchor-round2-sample2",anchor),
         ("new1",smalls["1"]),("new2",smalls["2"]),("new3",smalls["3"])]
combined=Image.new("RGB",(74*len(sources),74))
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
def stats(px):
    n=len(px)
    return {"mean_luminance":round(sum(0.299*r+0.587*g+0.114*b for r,g,b in px)/n,2),
            "greenish_share":round(sum(1 for r,g,b in px if g>r+8 and g>=b and g>40)/n,4),
            "brownish_share":round(sum(1 for r,g,b in px if r>g+15 and g>b+5 and r>60)/n,4),
            "pale_chalk_share":round(sum(1 for r,g,b in px if r>150 and g>150 and b>145 and max(r,g,b)-min(r,g,b)<25)/n,4)}
results={}
for n in ["1","2","3"]:
    cache={}; out=Image.new("RGB",(74,74))
    out.putdata([nearest(px,cache) for px in smalls[n].getdata()])
    colours=len(set(out.getdata()))
    dest=OUTDIR/f"bfloor3-sample{n}.png"; out.save(dest)
    chk=load(dest); assert chk.size==(74,74), chk.size
    results[n]={"raw_path":str(raws[n]),"final_path":str(dest),"final_size":list(chk.size),
                "colour_count_final":colours,"palette_count":len(palette),"attempt":choice.get(n,"1"),**stats(list(chk.getdata()))}
    print(f"sample{n} {dest} colours={colours} {results[n]}")
    S=74*4
    sheet=Image.new("RGB",(S+16,S+16),(0,0,0)); sheet.paste(chk.resize((S,S),Image.NEAREST),(8,8))
    sheet.save(WORK/f"bfloor3-sample{n}-4x-on-black.png")
results["_anchor_round2_sample2"]=stats(list(anchor.getdata()))
S=74*4
sheet=Image.new("RGB",(4*S+40,S+16),(0,0,0))
sheet.paste(anchor.resize((S,S),Image.NEAREST),(8,8))
for i,n in enumerate(["1","2","3"]):
    im=load(OUTDIR/f"bfloor3-sample{n}.png")
    sheet.paste(im.resize((S,S),Image.NEAREST),(16+S+i*(S+8),8))
sheet.save(WORK/"bfloor3-samples-4x-contact.png")
results["_palette_count"]=len(palette); results["_choice"]=choice
(WORK/"post-results.json").write_text(json.dumps(results,indent=1))
print(json.dumps(results,indent=1))
