import json, pathlib
from PIL import Image

refs=[
 "design/monsters/lizardman-profile-v01.png",
 "design/monsters/originals/troll.png",
 "design/monsters/originals/dragon.png",
]
palette=set()
for p in refs:
    rgba=Image.open(p).convert("RGBA")
    for r,g,b,a in rgba.getdata():
        if a==0: continue
        if (r,g,b)==(0,0,0): continue
        palette.add((r,g,b))
palette=sorted(palette)
print("palette",len(palette))
# for speed use list
def nearest(r,g,b):
    best=None; bd=1<<60
    for pr,pg,pb in palette:
        d=(r-pr)**2+(g-pg)**2+(b-pb)**2
        if d<bd:
            bd=d; best=(pr,pg,pb)
            if bd==0: break
    return best

results={}
for short in ["lizard-man"]:
    rawp=f"design/monsters/successors/raw-{short}.png"
    im=Image.open(rawp).convert("RGBA")
    raw_alpha=im.getchannel("A").getextrema()
    small=im.resize((56,62), Image.NEAREST)
    out=Image.new("RGBA",(56,62),(0,0,0,0))
    pix=[]
    for r,g,b,a in small.getdata():
        if a==0:
            pix.append((0,0,0,0))
        else:
            nr,ng,nb=nearest(r,g,b)
            pix.append((nr,ng,nb,a))
    out.putdata(pix)
    outpath=f"design/monsters/successors/{short}-sprite.png"
    out.save(outpath)
    alpha_after=out.getchannel("A").getextrema()
    cols={(r,g,b) for r,g,b,a in out.getdata() if a>0}
    # black composite enlarged 4x
    bg=Image.new("RGBA",(56,62),(0,0,0,255))
    comp=Image.alpha_composite(bg,out).convert("RGB")
    big=comp.resize((56*4,62*4), Image.NEAREST)
    comppath=f"design/monsters/process/lizard-man/gen-{short}-on-black.png"
    big.save(comppath)
    # also raw thumbnail on black for eyeballing source quality
    rbg=Image.new("RGBA",im.size,(0,0,0,255))
    Image.alpha_composite(rbg,im).convert("RGB").resize((280,350), Image.NEAREST).save(f"design/monsters/process/lizard-man/raw-{short}-on-black-thumb.png") if False else None
    info={"raw_size":list(im.size),"raw_alpha":raw_alpha,"sprite_size":list(out.size),"alpha_after":alpha_after,"palette_colors_used":len(cols),"out":outpath,"composite":comppath}
    print(short, info)
    results[short]=info
pathlib.Path("design/monsters/process/lizard-man/post-results.json").write_text(json.dumps(results,indent=1))
