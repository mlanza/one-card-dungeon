import json, pathlib
from PIL import Image
VARIANTS=["plain-a","stone-block","stairs","plain-b","brick-wall"]
def load(p): 
    im=Image.open(p).convert("RGB"); im.load(); return im
origs={v:load(f"design/dungeon/originals/{v}.png") for v in VARIANTS}
# combined strip 370x74
combined=Image.new("RGB",(74*5,74))
for i,v in enumerate(VARIANTS): combined.paste(origs[v],(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette()  # 768 list
palette=[tuple(pal[i*3:i*3+3]) for i in range(64)]
# actual colours used in quantized combined
used=sorted(set(q.getdata()))
palette=[palette[i] for i in used]
print(f"palette colours used in originals quantize: {len(palette)}")
for c in palette: print("#%02x%02x%02x"%c)
pathlib.Path("design/dungeon/process/tiles-gen/palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette]},indent=1))
def nearest(px):
    # brute force
    best=None; bd=1e18
    for c in palette:
        d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
        if d<bd: bd=d; best=c
    return best
# cache mapping for resized pixels
results={}
outdir=pathlib.Path("design/monsters/successors/tiles")
for v in VARIANTS:
    raw=load(outdir/f"raw-{v}.png")
    small=raw.resize((74,74), Image.NEAREST)
    cache={}
    out=Image.new("RGB",(74,74))
    pix=[]
    for px in small.getdata():
        if px not in cache: cache[px]=nearest(px)
        pix.append(cache[px])
    out.putdata(pix)
    colours=len(set(out.getdata()))
    dest=outdir/f"{v}.png"
    out.save(dest)
    # verify reload
    chk=load(dest)
    results[v]={"raw_size":list(raw.size),"final_size":list(chk.size),"colour_count":colours,"final_path":str(dest),"orig_colour_count":len(set(origs[v].getdata()))}
    print(v, "raw",raw.size,"final",chk.size,"colours",colours,"orig_colours",results[v]["orig_colour_count"],dest)
pathlib.Path("design/dungeon/process/tiles-gen/post-results.json").write_text(json.dumps({"palette_count":len(palette),"variants":results},indent=1))
# contact sheet: originals row + successors row at 3x NEAREST on neutral dark grey, labels via added margin? Keep simple tiles with gaps
SCALE=3; S=74*SCALE; GAP=12; PAD=16
W=PAD*2+GAP*4+5*S; H=PAD*2+GAP+S*2
sheet=Image.new("RGB",(W,H),(32,32,32))
for i,v in enumerate(VARIANTS):
    x=PAD+i*(S+GAP)
    sheet.paste(origs[v].resize((S,S),Image.NEAREST),(x,PAD))
    succ=load(outdir/f"{v}.png")
    sheet.paste(succ.resize((S,S),Image.NEAREST),(x,PAD+S+GAP))
sheet.save("design/dungeon/process/tiles-gen/contact.png")
print("contact",sheet.size,"design/dungeon/process/tiles-gen/contact.png")
# also raw thumbs for framing check
rsheet=Image.new("RGB",(W,H),(32,32,32))
for i,v in enumerate(VARIANTS):
    x=PAD+i*(S+GAP)
    rsheet.paste(load(outdir/f"raw-{v}.png").resize((S,S),Image.NEAREST),(x,PAD+S+GAP))
    rsheet.paste(origs[v].resize((S,S),Image.NEAREST),(x,PAD))
rsheet.save("design/dungeon/process/tiles-gen/contact-raw.png")
print("raw contact saved")
