import json, pathlib
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
ORIGDIR=pathlib.Path("design/tiles")
WORK=pathlib.Path("design/dungeon/process/flat-tile")
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im

raw_path=OUTDIR/"raw-plain-a-flat.png"
raw=load(raw_path)
raw_small=raw.resize((74,74),Image.NEAREST)

orig_paths=sorted(ORIGDIR.glob("*.png"))
# set-1 tiles: first-set successors, exclude v2/v3 variants and flat final itself
succ_names=["plain-a.png","plain-b.png","stone-block.png","stairs.png","brick-wall.png"]
succ_paths=[OUTDIR/n for n in succ_names]

sources=[]
for p in orig_paths: sources.append((f"orig:{p.name}", load(p)))
for p in succ_paths: sources.append((f"set1:{p.name}", load(p)))
sources.append(("new:raw-flat-74", raw_small))
print("palette sources:", [n for n,_ in sources])

W=74*len(sources); combined=Image.new("RGB",(W,74))
for i,(_,im) in enumerate(sources): combined.paste(im.resize((74,74),Image.NEAREST),(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
used=sorted(set(q.getdata())); palette=[full[i] for i in used]
print(f"palette colours used: {len(palette)}")
(WORK/"palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],"sources":[n for n,_ in sources]},indent=1))

def nearest(px,cache):
    if px in cache: return cache[px]
    best=None; bd=1e18
    for c in palette:
        d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
        if d<bd: bd=d; best=c
    cache[px]=best; return best

cache={}
out=Image.new("RGB",(74,74))
out.putdata([nearest(px,cache) for px in raw_small.getdata()])
colours=len(set(out.getdata()))
dest=OUTDIR/"plain-a-flat.png"; out.save(dest)
chk=load(dest); assert chk.size==(74,74)
print(f"final {dest} {chk.size} colours={colours}")

def mean_darkness(im, rows):
    # darkness = 255 - mean luminance (0.299,0.587,0.114); also return mean luminance
    vals=[]
    px=im.load()
    for y in rows:
        for x in range(im.width):
            r,g,b=px[x,y]; vals.append(0.299*r+0.587*g+0.114*b)
    meanlum=sum(vals)/len(vals)
    return {"rows":f"{rows.start}-{rows.stop-1}","mean_luminance":round(meanlum,3),"mean_darkness":round(255-meanlum,3),"n":len(vals)}

ref_succ=load(OUTDIR/"plain-a.png")
ref_orig=load(ORIGDIR/"plain-a.png")
band={
 "final_flat": {"mid30_45":mean_darkness(chk,range(30,46)), "bottom60_73":mean_darkness(chk,range(60,74))},
 "raw_small_prepalette": {"mid30_45":mean_darkness(raw_small,range(30,46)), "bottom60_73":mean_darkness(raw_small,range(60,74))},
 "succ_plain_a": {"mid30_45":mean_darkness(ref_succ,range(30,46)), "bottom60_73":mean_darkness(ref_succ,range(60,74))},
 "orig_plain_a": {"mid30_45":mean_darkness(ref_orig,range(30,46)), "bottom60_73":mean_darkness(ref_orig,range(60,74))},
}
# also edge bands for final: top/bottom/left/right 0-7 vs centre
def edge_means(im):
    px=im.load()
    def m(coords):
        v=[0.299*px[x,y][0]+0.587*px[x,y][1]+0.114*px[x,y][2] for x,y in coords]
        return round(sum(v)/len(v),3)
    return {
      "top0_6":m([(x,y) for y in range(0,7) for x in range(74)]),
      "bottom67_73":m([(x,y) for y in range(67,74) for x in range(74)]),
      "left0_6":m([(x,y) for y in range(74) for x in range(0,7)]),
      "right67_73":m([(x,y) for y in range(74) for x in range(67,74)]),
      "centre30_45x30_45":m([(x,y) for y in range(30,46) for x in range(30,46)]),
    }
band["final_edges_luminance"]=edge_means(chk)
band["succ_edges_luminance"]=edge_means(ref_succ)
print(json.dumps(band,indent=1))

# composite check: final at 4x on black, plus comparison raw preview
S=74*4
sheet=Image.new("RGB",(S+16, S+16),(0,0,0))
sheet.paste(chk.resize((S,S),Image.NEAREST),(8,8))
sheet.save(WORK/"plain-a-flat-4x-on-black.png")
# side-by-side final vs succ at 4x on black for inspection
sheet2=Image.new("RGB",(2*S+24, S+16),(0,0,0))
sheet2.paste(chk.resize((S,S),Image.NEAREST),(8,8))
sheet2.paste(ref_succ.resize((S,S),Image.NEAREST),(S+16,8))
sheet2.save(WORK/"final-vs-succ-4x-on-black.png")
# raw preview downscaled for inspection (not 1024 heavy)
raw.resize((512,512),Image.NEAREST).save(WORK/"raw-plain-a-flat-preview512.png")
# neighbour contact: final flanked by succ/original at 4x
sheet3=Image.new("RGB",(3*S+32, S+16),(32,32,32))
for i,im in enumerate([ref_orig, chk, ref_succ]): sheet3.paste(im.resize((S,S),Image.NEAREST),(8+i*(S+8),8))
sheet3.save(WORK/"neighbours-4x.png")

results={"raw_path":str(raw_path),"raw_size":list(raw.size),"raw_mode":raw.mode,
 "final_path":str(dest),"final_size":list(chk.size),"final_mode":chk.mode,"colour_count_final":colours,
 "palette_count":len(palette),"band_check":band}
(WORK/"post-results.json").write_text(json.dumps(results,indent=1))
print("saved checks to", WORK)
