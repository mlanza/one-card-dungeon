import json, pathlib, glob
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
ORIGDIR=pathlib.Path("design/tiles")
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im

orig_paths=sorted(ORIGDIR.glob("*.png"))
succ_paths=sorted(OUTDIR.glob("*.png"))
# exclude any pre-existing v2/v3 finals if rerun
succ_paths=[p for p in succ_paths if "plain-a-v2" not in p.name and "plain-a-v3" not in p.name]
raw_v2=load(OUTDIR/"raw-plain-a-v2.png"); raw_v3=load(OUTDIR/"raw-plain-a-v3.png")
v2_small=raw_v2.resize((74,74),Image.NEAREST); v3_small=raw_v3.resize((74,74),Image.NEAREST)

sources=[]
for p in orig_paths: sources.append((f"orig:{p.name}", load(p)))
for p in succ_paths: sources.append((f"succ:{p.name}", load(p)))
sources.append(("new:v2-74", v2_small)); sources.append(("new:v3-74", v3_small))
print("palette sources:", [n for n,_ in sources])

# combined strip
W=74*len(sources); combined=Image.new("RGB",(W,74))
for i,(_,im) in enumerate(sources): combined.paste(im.resize((74,74),Image.NEAREST),(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
used=sorted(set(q.getdata())); palette=[full[i] for i in used]
print(f"palette colours used: {len(palette)} (<=64 required)")
for c in palette: print("#%02x%02x%02x"%c)
pathlib.Path("design/dungeon/process/plain-variants/palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],"sources":[n for n,_ in sources]},indent=1))

def nearest(px,cache):
    if px in cache: return cache[px]
    best=None; bd=1e18
    for c in palette:
        d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
        if d<bd: bd=d; best=c
    cache[px]=best; return best

results={}
for v,small,raw in [("v2",v2_small,raw_v2),("v3",v3_small,raw_v3)]:
    cache={}; out=Image.new("RGB",(74,74))
    out.putdata([nearest(px,cache) for px in small.getdata()])
    colours=len(set(out.getdata()))
    dest=OUTDIR/f"plain-a-{v}.png"; out.save(dest)
    chk=load(dest)
    assert chk.size==(74,74), chk.size
    results[v]={"raw_size":list(raw.size),"raw_path":str(OUTDIR/f"raw-plain-a-{v}.png"),"final_size":list(chk.size),"colour_count":colours,"final_path":str(dest)}
    print(v,"raw",raw.size,"final",chk.size,"colours",colours,dest)
pathlib.Path("design/dungeon/process/plain-variants/post-results.json").write_text(json.dumps({"palette_count":len(palette),"variants":results},indent=1))

# contact sheet v1,v2,v3 at 3x NEAREST side by side, dark bg
SCALE=3; S=74*SCALE; GAP=12; PAD=16
W=PAD*2+GAP*2+3*S; H=PAD*2+S
sheet=Image.new("RGB",(W,H),(32,32,32))
tiles=[load(OUTDIR/"plain-a.png"), load(OUTDIR/"plain-a-v2.png"), load(OUTDIR/"plain-a-v3.png")]
for i,im in enumerate(tiles): sheet.paste(im.resize((S,S),Image.NEAREST),(PAD+i*(S+GAP),PAD))
sheet.save("design/dungeon/process/plain-variants/contact.png")
print("contact",sheet.size,"design/dungeon/process/plain-variants/contact.png")
# also raw preview sheet for inspection
rsheet=Image.new("RGB",(W,H),(32,32,32))
for i,im in enumerate([load(OUTDIR/"plain-a.png"), raw_v2, raw_v3]): rsheet.paste(im.resize((S,S),Image.NEAREST),(PAD+i*(S+GAP),PAD))
rsheet.save("design/dungeon/process/plain-variants/contact-raw.png"); print("raw contact saved")
