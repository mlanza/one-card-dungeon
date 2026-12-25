import json, pathlib, sys
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
ORIGDIR=pathlib.Path("design/tiles")
WORK=pathlib.Path("design/dungeon/process/walls2")

TILES={
 "stone-block": ("raw-stone-block-v2.png","stone-block-v2.png","stone-block.png"),
 "brick-wall": ("raw-brick-wall-v3.png","brick-wall-v3.png","brick-wall.png"),
 "brick-wall-v4": ("raw-brick-wall-v4.png","brick-wall-v4.png","brick-wall.png"),
}
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im

def process(tile):
    raw_name, final_name, orig_name = TILES[tile]
    raw=load(OUTDIR/raw_name)
    raw_small=raw.resize((74,74),Image.NEAREST)
    orig=load(ORIGDIR/orig_name)
    # Palette anchored on the ORIGINAL tile itself: quantize original to <=64 colours
    q=orig.quantize(colors=64, method=Image.MEDIANCUT)
    pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
    used=sorted(set(q.getdata())); palette=[full[i] for i in used]
    print(f"{tile}: palette from {orig_name} colours used={len(palette)}")
    (WORK/f"palette64-{tile}.json").write_text(json.dumps({"tile":tile,"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],"source":orig_name},indent=1))
    cache={}
    def nearest(px):
        if px in cache: return cache[px]
        best=None; bd=1e18
        for c in palette:
            d=(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2
            if d<bd: bd=d; best=c
        cache[px]=best; return best
    out=Image.new("RGB",(74,74))
    out.putdata([nearest(px) for px in raw_small.getdata()])
    colours=len(set(out.getdata()))
    dest=OUTDIR/final_name; out.save(dest)
    chk=load(dest); assert chk.size==(74,74)
    print(f"final {dest} {chk.size} colours={colours}")
    # 4x side-by-side original vs final (new left? orig left, final right), on black
    S=74*4
    sheet=Image.new("RGB",(2*S+24, S+16),(0,0,0))
    sheet.paste(orig.resize((S,S),Image.NEAREST),(8,8))
    sheet.paste(chk.resize((S,S),Image.NEAREST),(S+16,8))
    sheet_path=WORK/f"{tile}-orig-vs-final-4x.png"; sheet.save(sheet_path)
    # also final alone 4x
    solo=Image.new("RGB",(S+16,S+16),(0,0,0)); solo.paste(chk.resize((S,S),Image.NEAREST),(8,8))
    solo.save(WORK/f"{tile}-final-4x.png")
    results={"tile":tile,"raw_path":str(OUTDIR/raw_name),"raw_size":list(raw.size),"raw_mode":raw.mode,
     "final_path":str(dest),"final_size":list(chk.size),"final_mode":chk.mode,"colour_count_final":colours,
     "palette_count":len(palette),"palette_source":orig_name,"sheet":str(sheet_path)}
    (WORK/f"post-{tile}.json").write_text(json.dumps(results,indent=1))
    print(json.dumps(results,indent=1))
    return results

if __name__=="__main__":
    tiles=sys.argv[1:] or list(TILES)
    for t in tiles: process(t)
