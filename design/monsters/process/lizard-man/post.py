import pathlib, json
from PIL import Image
refs=[
 "design/monsters/lizardman-profile-v01.png",
 "design/monsters/originals/troll.png",
 "design/monsters/originals/dragon.png",
]
palette=set()
for p in refs:
    im=Image.open(p)
    print(p, im.size, im.mode, "alpha extrema", im.getchannel("A").getextrema() if "A" in im.getbands() else None)
    rgba=im.convert("RGBA")
    cols=set()
    for r,g,b,a in rgba.getdata():
        if a==0: continue
        if (r,g,b)==(0,0,0): continue
        cols.add((r,g,b))
    print("  opaque non-black unique RGB:", len(cols))
    palette|=cols
print("SHARED PALETTE", len(palette))
print(sorted(palette))
pathlib.Path("design/monsters/process/lizard-man/palette.json").write_text(json.dumps(sorted([list(c) for c in palette]),indent=1))

for short in ["lizard-man"]:
    rawp=f"design/monsters/successors/raw-{short}.png"
    im=Image.open(rawp)
    print("\n",short, im.size, im.mode, "bands", im.getbands())
    if "A" in im.getbands():
        print(" alpha extrema raw:", im.getchannel("A").getextrema())
    else:
        print(" alpha: NO ALPHA CHANNEL")
