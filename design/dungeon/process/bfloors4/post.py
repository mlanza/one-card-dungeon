import json, pathlib, sys
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors4")
ANCHOR=OUTDIR/"bfloor2-sample2.png"  # round-2 B = palette anchor (contract)
NAMES=["cracks","mold","dots","chalk"]
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im
choice={}
for a in sys.argv[1:]:
    k,v=a.split(":"); choice[k]=v
raws={}; smalls={}
for n in NAMES:
    att=choice.get(n,"1")
    suffix="" if att=="1" else f"-{att}"
    rp=OUTDIR/f"raw-bfloor4-{n}{suffix}.png"
    if not rp.exists():
        print(f"MISSING {rp}"); sys.exit(1)
    raws[n]=rp; smalls[n]=load(rp).resize((74,74),Image.NEAREST)
    print(f"{n} attempt={att} raw={rp}")
anchor=load(ANCHOR)
# ONE shared palette <=64, ANCHORED ON round-2 B: seed with ALL of the anchor final's own
# colours (52, including its greens), then add colours the new tiles need that the anchor
# lacks - molld greens, chalk pales, and median-cut colours from the new tiles - until 64.
# (Naive median-cut over the combined strip wasted boxes on near-identical greys and
# collapsed the mold greens to grey in attempt 1, so seeding is the anchored fix.)
sources=[("anchor-round2B",anchor)]+[(n,smalls[n]) for n in NAMES]
combined=Image.new("RGB",(74*len(sources),74))
for i,(_,im) in enumerate(sources): combined.paste(im,(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
used=sorted(set(q.getdata())); median_cols=[full[i] for i in used]

def _buckets(pixels, maxn):
    # luminance-bucket centroid colours (deterministic)
    if not pixels: return []
    px=sorted(pixels, key=lambda c: 0.299*c[0]+0.587*c[1]+0.114*c[2])
    out=[]; per=max(1,len(px)//maxn)
    for i in range(0,len(px),per):
        chunk=px[i:i+per]
        out.append(tuple(round(sum(c[j] for c in chunk)/len(chunk)) for j in range(3)))
        if len(out)>=maxn: break
    return out

palette=list(dict.fromkeys(anchor.getdata()))  # anchor colours first, order-stable
# forced mold greens from the mold tile (greenish pixels), up to 5 luminance bands
green_px=[c for c in smalls["mold"].getdata() if c[1]>c[0]+6 and c[1]>=c[2] and c[1]>40]
for c in _buckets(green_px,5):
    if c not in palette: palette.append(c)
# forced chalk pales from the chalk tile: brightest low-saturation pixels, up to 3 bands
all_px=list(smalls["chalk"].getdata())
meanlum=sum(0.299*r+0.587*g+0.114*b for r,g,b in all_px)/len(all_px)
pale_px=[c for c in all_px if (0.299*c[0]+0.587*c[1]+0.114*c[2])>meanlum+18 and max(c)-min(c)<28]
for c in _buckets(pale_px,3):
    if c not in palette: palette.append(c)
# then median-cut colours, most distant from current palette first, until 64
def _mindist(c):
    return min((c[0]-p[0])**2+(c[1]-p[1])**2+(c[2]-p[2])**2 for p in palette)
for c in sorted(median_cols, key=_mindist, reverse=True):
    if len(palette)>=64: break
    if c not in palette and _mindist(c)>60: palette.append(c)
# if still room (anchor+forced < 64 and no median colour passed threshold), relax threshold
while len(palette)<64:
    cands=[c for c in median_cols if c not in palette]
    if not cands: break
    c=max(cands, key=_mindist); palette.append(c)
palette=palette[:64]
print(f"palette colours used: {len(palette)} (<=64: {len(palette)<=64}); anchor-seeded={len(set(anchor.getdata()))}")
(WORK/"palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],
    "sources":[n for n,_ in sources],"anchor":str(ANCHOR),"choice":choice,
    "method":"anchor colours seeded + forced mold-green/chalk-pale bands + median-cut fill to 64"},indent=1))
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
for n in NAMES:
    cache={}; out=Image.new("RGB",(74,74))
    out.putdata([nearest(px,cache) for px in smalls[n].getdata()])
    colours=len(set(out.getdata()))
    dest=OUTDIR/f"bfloor4-{n}.png"; out.save(dest)
    chk=load(dest); assert chk.size==(74,74), chk.size
    results[n]={"raw_path":str(raws[n]),"final_path":str(dest),"final_size":list(chk.size),
                "colour_count_final":colours,"palette_count":len(palette),"attempt":choice.get(n,"1"),**stats(list(chk.getdata()))}
    print(f"{n} {dest} colours={colours} {results[n]}")
    S=74*4
    sheet=Image.new("RGB",(S+16,S+16),(0,0,0)); sheet.paste(chk.resize((S,S),Image.NEAREST),(8,8))
    sheet.save(WORK/f"bfloor4-{n}-4x-on-black.png")
results["_anchor_round2B"]=stats(list(anchor.getdata()))
# diagnostics vs refs (not deliverables)
for label,path in [("_ref_round1S2",OUTDIR/"bfloor-sample2.png"),("_ref_round2B",ANCHOR)]:
    if path.exists(): results[label]=stats(list(load(path).getdata()))
# combined 4x contact sheet: [anchor | cracks mold dots chalk]
S=74*4
sheet=Image.new("RGB",(5*S+48,S+16),(0,0,0))
sheet.paste(anchor.resize((S,S),Image.NEAREST),(8,8))
for i,n in enumerate(NAMES):
    im=load(OUTDIR/f"bfloor4-{n}.png")
    sheet.paste(im.resize((S,S),Image.NEAREST),(16+S+i*(S+8),8))
sheet.save(WORK/"bfloor4-samples-4x-contact.png")
# set-only contact sheet (the 4 tiles, no anchor)
sheet2=Image.new("RGB",(4*S+40,S+16),(0,0,0))
for i,n in enumerate(NAMES):
    im=load(OUTDIR/f"bfloor4-{n}.png")
    sheet2.paste(im.resize((S,S),Image.NEAREST),(8+i*(S+8),8))
sheet2.save(WORK/"bfloor4-set-4x-contact.png")
results["_palette_count"]=len(palette); results["_choice"]=choice
(WORK/"post-results.json").write_text(json.dumps(results,indent=1))
print(json.dumps(results,indent=1))
