import json, pathlib, sys
from PIL import Image
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors5")
NAMES=["cracks","mold","dots","chalk"]
ANCHOR=OUTDIR/"bfloor2-sample2.png"      # Sample-2 grey family
GOOD=pathlib.Path("design/dungeon/successors/tiles/plain-a-v3.png")  # value-depth reference
def load(p): im=Image.open(p).convert("RGB"); im.load(); return im
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]
choice={}
for a in sys.argv[1:]:
    k,v=a.split(":"); choice[k]=v
raws={}; smalls={}
for n in NAMES:
    att=choice.get(n,"1"); suffix="" if att=="1" else f"-{att}"
    rp=OUTDIR/f"raw-bfloor5-{n}{suffix}.png"
    if not rp.exists(): print(f"MISSING {rp}"); sys.exit(1)
    raws[n]=rp; smalls[n]=load(rp).resize((74,74),Image.NEAREST); print(f"{n} attempt={att} raw={rp}")
anchor=load(ANCHOR); good=load(GOOD)
# ---- ONE shared palette <=64 with WIDE value range ----
# Pool: 4 new tiles + Sample-2 anchor. Non-green pixels -> 46 equal-count luminance buckets
# (centroids span darkest bottom-shade to palest upper-right/chalk, mimicking plain-a-v3's
# value depth but in Sample-2 greys). Greenish pixels -> 8 luminance buckets (mold greens kept green).
# Then median-cut colours fill remaining slots to 64, most-distant first.
pool=[]
for im in list(smalls.values())+[anchor]: pool+=list(im.getdata())
def buckets(pixels,maxn):
    if not pixels: return []
    px=sorted(pixels,key=lum); out=[]; per=max(1,len(px)//maxn)
    for i in range(0,len(px),per):
        ch=px[i:i+per]; out.append(tuple(round(sum(c[j] for c in ch)/len(ch)) for j in range(3)))
        if len(out)>=maxn: break
    return out
grey_px=[c for c in pool if not (c[1]>c[0]+6 and c[1]>=c[2] and c[1]>40)]
green_px=[c for c in pool if c[1]>c[0]+6 and c[1]>=c[2] and c[1]>40]
palette=list(dict.fromkeys(buckets(grey_px,46)+buckets(green_px,8)))
combined=Image.new("RGB",(74*5,74))
for i,im in enumerate(list(smalls.values())+[anchor]): combined.paste(im,(i*74,0))
q=combined.quantize(colors=64, method=Image.MEDIANCUT)
pal=q.getpalette(); full=[tuple(pal[i*3:i*3+3]) for i in range(64)]
median_cols=[full[i] for i in sorted(set(q.getdata()))]
def mindist(c): return min((c[0]-p[0])**2+(c[1]-p[1])**2+(c[2]-p[2])**2 for p in palette) if palette else 1e18
for c in sorted(median_cols,key=mindist,reverse=True):
    if len(palette)>=64: break
    if c not in palette: palette.append(c)
palette=palette[:64]
plums=[round(lum(c),1) for c in palette]
print(f"palette: {len(palette)} colours, luminance range {min(plums)}..{max(plums)} (plain-a-v3 range 48..172 for depth comparison)")
(WORK/"palette64.json").write_text(json.dumps({"count":len(palette),"colours":["#%02x%02x%02x"%c for c in palette],
 "luminance_range":[min(plums),max(plums)],"sources":NAMES+["anchor-bfloor2-sample2"],"good_example":str(GOOD),"choice":choice,
 "method":"46 luminance buckets of non-green + 8 of mold-green from pooled tiles+anchor, median-cut fill to 64"},indent=1))
def nearest(px,cache):
    if px in cache: return cache[px]
    best=min(palette,key=lambda c:(px[0]-c[0])**2+(px[1]-c[1])**2+(px[2]-c[2])**2); cache[px]=best; return best
def stats(im):
    px=list(im.getdata()); n=len(px); ls=sorted(lum(c) for c in px); w,h=im.size
    def qmean(x0,x1,y0,y1):
        s=[lum(im.getpixel((x,y))) for y in range(y0,y1) for x in range(x0,x1)]; return round(sum(s)/len(s),1)
    return {"mean_luminance":round(sum(ls)/n,2),"lum_min":round(ls[0],1),"lum_p5":round(ls[int(.05*n)],1),
      "lum_p95":round(ls[int(.95*n)-1],1),"lum_max":round(ls[-1],1),"lum_range_p5_p95":round(ls[int(.95*n)-1]-ls[int(.05*n)],1),
      "top_right_mean":qmean(w//2,w,0,h//2),"bottom_mean":qmean(0,w,2*h//3,h),"top_mean":qmean(0,w,0,h//3),
      "greenish_share":round(sum(1 for r,g,b in px if g>r+8 and g>=b and g>40)/n,4),
      "brownish_share":round(sum(1 for r,g,b in px if r>g+15 and g>b+5 and r>60)/n,4),
      "pale_share":round(sum(1 for r,g,b in px if r>150 and g>150 and b>145 and max(r,g,b)-min(r,g,b)<25)/n,4)}
results={}
for n in NAMES:
    cache={}; out=Image.new("RGB",(74,74)); out.putdata([nearest(px,cache) for px in smalls[n].getdata()])
    dest=OUTDIR/f"bfloor5-{n}.png"; out.save(dest); chk=load(dest); assert chk.size==(74,74)
    results[n]={"raw_path":str(raws[n]),"final_path":str(dest),"final_size":list(chk.size),"colour_count_final":len(set(chk.getdata())),
                "palette_count":len(palette),"attempt":choice.get(n,"1"),**stats(chk)}
    print(f"{n} colours={results[n]['colour_count_final']} {results[n]}")
    S=74*4; sheet=Image.new("RGB",(S+16,S+16),(0,0,0)); sheet.paste(chk.resize((S,S),Image.NEAREST),(8,8))
    sheet.save(WORK/f"bfloor5-{n}-4x-on-black.png")
results["_ref_plain_a_v3"]=stats(good); results["_ref_sample2"]=stats(anchor)
S=74*4
sheet=Image.new("RGB",(5*S+48,S+16),(0,0,0)); sheet.paste(good.resize((S,S),Image.NEAREST),(8,8))
for i,n in enumerate(NAMES): sheet.paste(load(OUTDIR/f"bfloor5-{n}.png").resize((S,S),Image.NEAREST),(16+S+i*(S+8),8))
sheet.save(WORK/"bfloor5-samples-4x-contact.png")
sheet2=Image.new("RGB",(4*S+40,S+16),(0,0,0))
for i,n in enumerate(NAMES): sheet2.paste(load(OUTDIR/f"bfloor5-{n}.png").resize((S,S),Image.NEAREST),(8+i*(S+8),8))
sheet2.save(WORK/"bfloor5-set-4x-contact.png")
results["_palette_count"]=len(palette); results["_palette_lum_range"]=[min(plums),max(plums)]; results["_choice"]=choice
(WORK/"post-results.json").write_text(json.dumps(results,indent=1))
print(json.dumps(results,indent=1))
