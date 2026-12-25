from PIL import Image
import sys, json
def family(p):
    r,g,b=p
    if r>150 and g<95 and b<95 and r-g>70: return 'red'
    if r>165 and 55<g<135 and b>105 and r-b>25: return 'pink'
    if g>135 and r<150 and b<150 and g-r>35: return 'green'
    if b>135 and g>120 and r<140 and b-r>40: return 'blue'
    if r>215 and g>195 and b<175: return 'yellow'
    if r>180 and g>180 and b>165: return 'white'
    return None
def clusters(img):
    W,H=img.size; px=img.load()
    mask={}
    for y in range(112,482):
        for x in range(30,400):
            f=family(px[x,y])
            if f: mask[(x,y)]=f
    seen=set(); out=[]
    for pt,f in list(mask.items()):
        if pt in seen: continue
        stack=[pt]; seen.add(pt); pts=[]
        while stack:
            x,y=stack.pop(); pts.append((x,y))
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    q=(x+dx,y+dy)
                    if q in mask and mask[q]==f and q not in seen:
                        seen.add(q); stack.append(q)
        if len(pts)>=3:
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
            out.append(dict(fam=f,n=len(pts),x0=min(xs),x1=max(xs),y0=min(ys),y1=max(ys)))
    return sorted(out,key=lambda d:(d['y0'],d['x0']))
for face in ('a','b'):
    im=Image.open(f'images/{face}-side-orig.webp').convert('RGB')
    cs=clusters(im)
    print(f'== {face} clusters={len(cs)}')
    for c in cs:
        if c['n']>=4:
            print(f"{c['fam']:6s} n={c['n']:3d} x{c['x0']:3d}-{c['x1']:3d} y{c['y0']:3d}-{c['y1']:3d} w={c['x1']-c['x0']+1} h={c['y1']-c['y0']+1}")
    json.dump(cs,open(f'design/dungeon/process/numerals/clusters-{face}.json','w'),indent=1)
