"""Cast-shadow overlay tiles (74x74 transparent PNGs) matching the originals'
pixelated wall shadows: solid dark at the seam, halftone dots (Bayer 4x4)
fading over ~16px. Canonical orientation: shadow along the BOTTOM edge;
rotate the asset in-engine for other edges. Corner = bottom+right edges.
Short edge = bottom-left half, tapering out (rotate for other corners;
flip horizontally for the other half of an edge)."""
import os
from PIL import Image
OUT=os.path.join(os.path.dirname(__file__),'tiles','shadows'); os.makedirs(OUT,exist_ok=True)
BAYER=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def intensity(d):
    if d<=2: return 1.0
    if d<=5: return 0.85
    if d<=8: return 0.55
    if d<=12: return 0.30
    if d<=16: return 0.12
    return 0.0
def make(kind):
    im=Image.new('RGBA',(74,74),(0,0,0,0)); px=im.load()
    for y in range(74):
        for x in range(74):
            db=73-y; dr=73-x
            if kind=='edge':
                inten=intensity(db)
            elif kind=='corner':
                inten=max(intensity(db),intensity(dr))
            elif kind=='short':
                inten=intensity(db)
                if x>=37: inten*= max(0.0,(45-x)/8)
            else: raise ValueError(kind)
            if inten<=0: continue
            if BAYER[y%4][x%4]/16.0 < inten:
                px[x,y]=(12,10,8,255)
    p=os.path.join(OUT,f'{kind}-shadow.png'); im.save(p); print('wrote',p)
    return im
edge=make('edge'); corner=make('corner'); short=make('short')
# demo composites: edge rotated onto plain-a successor; corner onto cobblestone; short onto plain-b
base='design/elements/successors/monsters/gen-trials/tiles/'
demo=Image.new('RGBA',(74*3+16,74),(30,30,30,255))
pa=Image.open(base+'plain-a-sunburst.png').convert('RGBA'); demo.alpha_composite(pa,(0,0)); demo.alpha_composite(edge,(74,0))
cob=Image.open('design/elements/successors/monsters/gen-trials/tiles2/cobblestone-sunburst.png').convert('RGBA'); demo.alpha_composite(cob,(148,0)); demo.alpha_composite(corner,(148,0))
demo.convert('RGB').resize((demo.width*3,demo.height*3),Image.NEAREST).save('.work/shadow-demo.png')
print('demo saved (plain-a, plain-a+edge, cobble+corner)')
