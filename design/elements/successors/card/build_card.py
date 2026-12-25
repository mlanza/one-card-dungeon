"""Build replacement card faces (A/B) as HTML/CSS at 431x600 from successor parts.
Adjust LAYOUT DATA below (grids, boxes, portraits, numerals) and rerun:
  python3 build_card.py   ->  card-a-v01.html, card-b-v01.html (same names = in-place revision)
Tile module: 74x74 at origin (30,112). Designed tiles carry no numbers;
numerals are the Press Start 2P font layer, positioned here.
"""
import os, random
SEED=20261225  # floor randomization seed: change to reshuffle, stable otherwise
OUT=os.path.dirname(os.path.abspath(__file__))
# FLIP CONVENTION (Director): "flip"/"rotate" the card = rotate the WHOLE card 180 degrees
# (opposing-player view), by toggling FLIP below and rerunning. Never simulate a flip by
# tweaking individual elements. Flip back by setting FLIP=False and rerunning.
FLIP=False  # Director 2026-12-25: rotate cards back upright to compare numerals like-for-like with the originals
TILES='../monsters/gen-trials/tiles/'
TILES2='../monsters/gen-trials/tiles2/'
TILES3='../monsters/gen-trials/tiles3/'
MON='../monsters/gen-trials/'
ICO='../monsters/gen-trials/attrs/'
SHADOW='../tiles/shadows/edge-shadow-v2.png'
# --- LAYOUT DATA -------------------------------------------------------------
# grid[variant]: plain-a, stone, stairs, plain-b, brick
GRIDS={
 'a':[["plain-a","plain-a","plain-a","plain-a","stairs"],
      ["plain-a","stone","plain-a","stone","plain-a"],
      ["plain-a","plain-a","plain-a","plain-a","plain-a"],
      ["plain-a","stone","plain-a","plain-a","plain-a"],
      ["stairs","plain-a","plain-a","plain-a","plain-a"]],
 'b':[["stairs","plain-a","plain-a","plain-a","plain-a"],
      ["plain-a","brick","plain-a","plain-a","plain-a"],
      ["plain-a","brick","plain-a","plain-a","brick"],
      ["plain-a","plain-a","plain-a","plain-a","plain-a"],
      ["plain-a","plain-a","plain-a","plain-a","stairs"]],
}
TILEIMG={'plain-a':TILES+'plain-a-sunburst.png','stone':TILES+'stone-block-v2-sunburst.png','stairs':TILES+'stairs-sunburst.png','plain-b':TILES+'plain-b-sunburst.png','brick':TILES+'brick-wall-v4-sunburst.png'}  # walls: closer clones of originals (Director), not identical
RAISED={'stone','brick','stairs'}  # stairs cast the halftone edge-shadow layer onto adjacent floors too (Director)
PLAIN_VARIANTS=[TILES+'plain-a-sunburst.png',TILES+'plain-a-v2-sunburst.png',TILES+'plain-a-v3-sunburst.png']  # (r+c)%3 rotation: orthogonal neighbours always differ
# B SIDE (Director): grey dungeon floors (bfloor6 emphasis set, randomized) + grey stairs — not the tan A tiles
PLAIN_VARIANTS_B=[TILES3+'bfloor7-cracks-sunburst.png',TILES3+'bfloor7-mold-sunburst.png',TILES3+'bfloor7-dots-sunburst.png',TILES3+'bfloor7-chalk-sunburst.png']  # bfloor6 set recolored to brick-wall palette (warm grey + red-brown in cracks), features preserved
STAIRS_B=TILES3+'bstairs-grey7-sunburst.png'
FACES={
 # Level markers next to each monster (Director): exactly 3 per monster — Tier n reads n, n+4, n+8.
 # Bottom (hero) colors Y/P/R per stat; top markers are opponent-read (W/G/B) and rendered rotated 180.
 'a':{ # top monster = Tier1 beholder (spider slot) stats spd5 atk4 def4 rng3 hp2; bottom = Tier3 cave troll, hero nums as printed
   'top':{'sprite':MON+'beholder-sunburst-sprite.png','nat':(56,62),'box':(80,80),'dx':-10,'top':29,'hp':2,'nums':[5,4,4,3],'markers':[('1','#cfcfcf'),('5','#4caf50'),('9','#3fa7d6')]},  # display box centered on original spider figure bbox (349,44,55x50)
   'bottom':{'sprite':MON+'cavetroll-sunburst-sprite.png','nat':(64,64),'box':(72,72),'dx':-5,'dy':3,'hp':5,'nums':[3,7,7,2],'markers':[('3','#e8c832'),('7','#e06ab0'),('11','#e03a2f')]},  # centered on original troll bbox (31,497,61x65)
 },
 'b':{
   'top':{'sprite':MON+'gpt-image-2.6-sunburst-sprite.png','nat':(56,62),'box':(70,84),'dx':-15,'top':30,'hp':3,'nums':[4,5,4,4],'markers':[('2','#cfcfcf'),('6','#4caf50'),('10','#3fa7d6')]},  # centered on original skeleton bbox (351,44,53x50)
   'bottom':{'sprite':MON+'chimera-sunburst-sprite.png','nat':(72,60),'box':(90,75),'dx':-17,'dy':2,'hp':5,'nums':[5,5,5,5],'markers':[('4','#e8c832'),('8','#e06ab0'),('12','#e03a2f')]},  # centered on original dragon bbox (29,496,63x66)
 },
}
ICONS={'speed':ICO+'speed-sunburst.png','attack':ICO+'attack-sunburst.png','defense':ICO+'defense-sunburst.png','range':ICO+'range-sunburst-v2.png','health':ICO+'health-sunburst.png'}
ICON_SIZE={'speed':(50,38),'attack':(47,39),'defense':(39,40),'range':(50,36),'health':(35,34)}  # original icon crop sizes, except speed/defense scaled down slightly (Director: shield/boots too high when rotated) — pixel-aligned swap
ORDER=['speed','attack','defense','range']  # upright reading order of ability boxes
# tile-edge numerals: (row, col, x, y, value, color, rot180). Tile/value/color/rotation MEASURED from the originals
# (colour-cluster bboxes, .work/numerals/); positions then SNAPPED to one consistent inset relative to the tile
# itself (Director): every TL numeral at (8,8); every BR numeral inset 8 from right/bottom (x=54 single / 42 double
# at 12px font, y=55). Rule: a number always sits at its owner's UPPER LEFT corner, with a little margin.
# TL = hero's upper-left, upright. BR = opponent's upper-left seen from hero side: rotated 180, value as the
# opponent reads it (hero-view \'6\' = opponent-read 9, hero-view \'9\' = 6, hero-view T/OT/Ƨ = 1/10/2).
RED,PINK,YEL,BLU,GRN,WHT='#e03a2f','#e06ab0','#e8c832','#3fa7d6','#4caf50','#cfcfcf'
TL8=(8,8); BR1=(54,55); BR2=(42,55)
NUMERALS={
 'a':[(1,2,*TL8,'11',RED,0),(1,4,*TL8,'11',RED,0),(2,3,*TL8,'7',PINK,0),(2,5,*TL8,'3',YEL,0),(3,5,*TL8,'11',RED,0),(4,5,*TL8,'7',PINK,0),
      (1,1,*BR1,'5',GRN,1),(1,3,*BR1,'9',BLU,1),(2,1,*BR1,'9',BLU,1),(3,1,*BR1,'1',WHT,1),(3,3,*BR1,'9',BLU,1),(4,1,*BR1,'5',GRN,1),(5,2,*BR1,'1',WHT,1),(5,4,*BR1,'5',GRN,1),(5,5,*BR1,'9',BLU,1)],
 'b':[(1,2,*TL8,'4',YEL,0),(1,4,*TL8,'8',PINK,0),(2,1,*TL8,'12',RED,0),(2,3,*TL8,'12',RED,0),(4,1,*TL8,'12',RED,0),(5,2,*TL8,'8',PINK,0),
      (1,5,*BR1,'6',GRN,1),(2,5,*BR2,'10',BLU,1),(3,4,*BR2,'10',BLU,1),(4,3,*BR2,'10',BLU,1),(4,4,*BR1,'6',GRN,1),(4,5,*BR1,'2',WHT,1),(5,1,*BR2,'10',BLU,1),(5,3,*BR1,'2',WHT,1),(5,4,*BR1,'6',GRN,1)],
}
# --- BUILD -------------------------------------------------------------------
def shadow_imgs(grid):
    out=[]
    for r in range(5):
        for c in range(5):
            if grid[r][c] in RAISED: continue
            x,y=30+c*74,112+r*74
            dirs=[]
            if r>0 and grid[r-1][c] in RAISED: dirs.append(('top',0))
            if r<4 and grid[r+1][c] in RAISED: dirs.append(('bottom',180))
            if c>0 and grid[r][c-1] in RAISED: dirs.append(('left',90))
            if c<4 and grid[r][c+1] in RAISED: dirs.append(('right',270))
            for name,rot in dirs:
                out.append(f'<img class="shadow" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" src="{SHADOW}">')
    return ''.join(out)
def boxes(face,top=True):
    d=FACES[face]['top' if top else 'bottom']; rot='transform:rotate(180deg);' if top else ''
    s=''
    # Original box rects measured by border-line projection: w68, pitch ~76; top y27 h69, bottom y502 h70.
    # (Was w64/pitch74 — box 4 drifted ~6px on a swap; Director pixel-perfect requirement.)
    xs=[30,106,182,258] if top else [101,177,254,330]; y=27 if top else 502; h=69 if top else 70; nt=37 if top else 34  # numeral lines: top rotated glyph rel5 (orig), bottom glyphs clear of icons/border
    for i in range(4):
        j=(3-i) if top else i; key=ORDER[j]  # top row is bottom row rotated 180: positions+stats reversed (reciprocal card)
        x=xs[i]; iw,ih=ICON_SIZE[key]
        # Icons overlap box top border as in originals. Bottom row rel tops: boots-12 sword-5 shield-11(incl bump) bow-5.
        # Top row (rotated 180 by box): design margins boots-14 sword-15 shield-19 bow-12 land rotated icons at orig hero rel ~45 (skin-swap L1/L2 check).
        _imt=f"margin-top:{ {'defense':-13,'speed':-8,'attack':-15,'range':-12}[key] if top else {'defense':-8,'speed':-9,'attack':-5,'range':-5}[key] }px;"  # shield/boots lowered 3px in rotated view too (mt maps directly through both rotations)
        s+=f'<div class="box" style="left:{x}px;top:{y}px;height:{h}px;{rot}"><img class="icon" style="width:{iw}px;height:{ih}px;{_imt}" src="{ICONS[key]}"><div class="num" style="top:{nt}px">{d["nums"][j]}</div></div>'
    return s
def fit(d):
    w0,h0=d['nat']; bw,bh=d['box']; sc=min(bw/w0,bh/h0); return round(w0*sc),round(h0*sc)
def portrait(face):
    t=FACES[face]['top']; b=FACES[face]['bottom']
    tw,th=fit(t); bw,bh=fit(b)
    s=f'<img class="mon" style="left:{431-14-tw+t.get("dx",0)}px;top:{t.get("top",22)}px;width:{tw}px;height:{th}px;transform:rotate(180deg)" src="{t["sprite"]}">'
    # monster-side heart: rotated 180 (opposing player), at original heart spot left/below top figure
    s+=f'<div class="heartwrap" style="left:320px;top:74px;transform:rotate(180deg)"><img src="{ICONS["health"]}"><span class="heartnum">{t["hp"]}</span></div>'
    s+=f'<img class="mon" style="left:{30+b.get("dx",0)}px;top:{490+b.get("dy",0)}px;width:{bw}px;height:{bh}px" src="{b["sprite"]}">'
    # hero-side heart: upright, overlapping portrait's top-right shoulder
    s+=f'<div class="heartwrap" style="left:18px;top:492px"><img src="{ICONS["health"]}"><span class="heartnum">{b["hp"]}</span></div>'  # hero heart DELIBERATELY left (Director): Troll/Chimera sprites leave their space at left, not at original heart spot
    def _mk(d): return ''.join(f'<span style="color:{c};margin-left:{0 if i==0 else 8}px">{v}</span>' for i,(v,c) in enumerate(d['markers']))  # per-stat colors; tight spacing matched to originals (stat starts ~21px apart, was 26-28px)
    s+=f'<div class="tilenum corner-nums" style="left:28px;top:560px">{_mk(b)}</div>'  # glyphs ~562-574: inside game crop (~579), clear of clipped bottoms
    s+=f'<div class="tilenum corner-nums" style="left:337px;top:15px;transform:rotate(180deg);transform-origin:center">{_mk(t)}</div>'  # top markers: opponent frame is rotated 180, so 'drop away from monster' = UP here (Director correction)
    return s
def numerals(face):
    s=''
    for r,c,nx,ny,val,col,rot in NUMERALS[face]:
        x,y=30+(c-1)*74+nx,112+(r-1)*74+ny
        tr='transform:rotate(180deg);transform-origin:center;' if rot else ''
        s+=f'<div class="tilenum" style="left:{x}px;top:{y}px;color:{col};{tr}">{val}</div>'
    return s
def build(face):
    grid=GRIDS[face]; tiles=''; rng=random.Random(SEED+(0 if face=='a' else 1000)); chosen={}
    for r in range(5):
        for c in range(5):
            _rot=''
            if grid[r][c]=='plain-a':
                _vars=PLAIN_VARIANTS_B if face=='b' else PLAIN_VARIANTS
                opts=[v for v in range(len(_vars)) if v!=chosen.get((r,c-1)) and v!=chosen.get((r-1,c))] or list(range(len(_vars)))
                vi=rng.choice(opts); chosen[(r,c)]=vi; _src=_vars[vi]; _rot=''  # no rotation: baked shading must stay on its authored edge
            elif face=='b' and grid[r][c]=='stairs':
                _src=STAIRS_B
            else:
                _src=TILEIMG[grid[r][c]]
            tiles+=f'<img class="tile" style="left:{30+c*74}px;top:{112+r*74}px;{_rot}" src="{_src}">'
    html=f'''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}} body{{background:#000;display:flex;justify-content:center}}
.card{{position:relative;width:431px;height:600px;background:#000;overflow:hidden;{'transform:rotate(180deg);' if FLIP else ''}font-family:'Press Start 2P',monospace}}
.tile{{position:absolute;width:74px;height:74px}}
.shadow{{position:absolute;width:74px;height:74px}}
.box{{position:absolute;width:68px;height:70px;background:#050505;border:2px solid rgba(170,170,185,0.22);border-radius:8px;text-align:center}}
.box .icon{{object-fit:contain;margin-top:-6px}}
.box .num{{position:absolute;left:0;right:0;color:#fff;font-size:30px;line-height:1}}  /* fixed numeral line per box (inline top: original glyph line rel 33 bottom / rel 4 rotated-top) */
.mon{{position:absolute}}
.hp{{position:absolute;font-size:11px}}
.heartwrap{{position:absolute;width:28px;height:27px}}  /* deliberate size for the left-side Troll/Chimera heart placement (Director) */
.heartwrap img{{width:28px;height:27px;display:block}}
.heartnum{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:11px;text-shadow:1px 0 #000,-1px 0 #000,0 1px #000,0 -1px #000,1px 1px #000,-1px -1px #000,1px -1px #000,-1px 1px #000}}
.corner-nums{{letter-spacing:0}}  /* markers share .tilenum wholesale (size/outline/shadows) — Director */
.tilenum{{position:absolute;font-size:12px;line-height:1;padding:1px 3px;margin:-1px -3px;background:rgba(20,12,6,.20);border-radius:3px;box-shadow:1px 1px 5px rgba(0,0,0,.55);text-shadow:1px 0 #000,-1px 0 #000,0 1px #000,0 -1px #000,1px 1px #000,-1px -1px #000,1px -1px #000,-1px 1px #000,2px 2px 0 rgba(0,0,0,.45)}}
</style><div class="card">
{tiles}{shadow_imgs(grid)}{boxes(face,True)}{boxes(face,False)}{portrait(face)}{numerals(face)}
</div>'''
    p=os.path.join(OUT,f'card-{face}-v01.html'); open(p,'w').write(html); print('wrote',p)
for f in ['a','b']: build(f)
