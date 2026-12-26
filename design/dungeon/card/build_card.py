"""Build replacement card faces (A/B) as HTML/CSS at 431x600 from successor parts.
Adjust LAYOUT DATA below (grids, boxes, portraits, numerals) and rerun:
  python3 build_card.py   ->  card-a-v02.html, card-b-v02.html (Sandy A / Slate B competition sets)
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
TILES='../successors/tiles/'
TILES2='../successors/tiles2/'
TILES3='../successors/tiles3/'
MON='../../monsters/successors/'
ICO='../../attributes/successors/'
SHADOW='../successors/shadows/edge-shadow-v2.png'
# --- LAYOUT DATA -------------------------------------------------------------
# grid[kind]: floor / stairs / wall (tile pools per face below)
GRIDS={
 'a':[["floor","floor","floor","floor","stairs"],
      ["floor","wall","floor","wall","floor"],
      ["floor","floor","floor","floor","floor"],
      ["wall","floor","floor","floor","floor"],
      ["stairs","floor","floor","floor","floor"]],
 'b':[["stairs","floor","floor","floor","floor"],
      ["floor","wall","floor","floor","floor"],
      ["floor","wall","floor","floor","wall"],
      ["floor","floor","floor","floor","floor"],
      ["floor","floor","floor","floor","stairs"]],
}
# Competition tile pools (Director rounds 1-2): A = Sandy family, B = Slate family.
COMP='../competition/'
POOLS={
 'a':{'floor':[COMP+'sandy/floor-1.png',COMP+'sandy/floor-2.png',COMP+'sandy/floor-3.png',COMP+'sandy/floor-4.png'],
      'stairs':COMP+'sandy/stairs.png','wall':COMP+'sandy/wall.png'},
 'b':{'floor':[COMP+'slate/floor-1.png',COMP+'slate/floor-2.png',COMP+'slate/floor-3.png',COMP+'slate/floor-4.png'],
      'stairs':COMP+'slate/stairs.png','wall':COMP+'slate/wall.png'},
}
FACES={
 # Level markers next to each monster (Director): exactly 3 per monster — Tier n reads n, n+4, n+8.
 # Bottom (hero) colors Y/P/R per stat; top markers are opponent-read (W/G/B) and rendered rotated 180.
 'a':{ # NEW LADDER (Director): A top = Tier1 drifting jelly, A bottom = Tier3 owlbear; B top = Tier2 goblin, B bottom = Tier4 minotaur. nums = [speed,attack,defense,range] from the stat board.
   'top':{'sprite':MON+'drifting-jelly-sprite.png','nat':(56,62),'box':(80,80),'dx':-10,'top':19,'hp':2,'nums':[5,3,3,2],'markers':[('1','#cfcfcf'),('5','#4caf50'),('9','#3fa7d6')]},  # display box centered on original spider figure bbox (349,44,55x50)
   'bottom':{'sprite':MON+'owlbear-sprite.png','nat':(56,62),'box':(80,80),'dx':-5,'dy':1,'hp':5,'nums':[3,6,6,2],'markers':[('3','#e8c832'),('7','#e06ab0'),('11','#e03a2f')]},  # centered on original troll bbox (31,497,61x65)
 },
 'b':{
   'top':{'sprite':MON+'goblin-sprite.png','nat':(56,62),'box':(70,84),'dx':-15,'top':30,'hp':3,'nums':[4,4,4,3],'markers':[('2','#cfcfcf'),('6','#4caf50'),('10','#3fa7d6')]},  # centered on original skeleton bbox (351,44,53x50)
   'bottom':{'sprite':MON+'minotaur-sprite.png','nat':(72,60),'box':(90,75),'dx':-17,'dy':2,'hp':5,'nums':[2,7,6,2],'markers':[('4','#e8c832'),('8','#e06ab0'),('12','#e03a2f')]},  # centered on original dragon bbox (29,496,63x66)
 },
}
ICONS={'speed':ICO+'speed.png','attack':ICO+'attack.png','defense':ICO+'defense.png','range':ICO+'range-v2.png','health':ICO+'health.png'}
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
    # Bottom box rects measured from originals: w68, pitch ~76, y502 h70. TOP ROW = exact 180 reciprocal of bottom
    # (Director: level 3 attributes are at the right position — use that; cards are reciprocals):
    # xs mirrored 431-(x+68), y=600-(502+70)=28, same h/icon margins/numeral line as bottom row.
    _bot=[101,177,254,330]; xs=[431-(x+68) for x in reversed(_bot)] if top else _bot; y=28 if top else 502; h=70; nt=34
    for i in range(4):
        j=(3-i) if top else i; key=ORDER[j]  # top row is bottom row rotated 180: positions+stats reversed (reciprocal card)
        x=xs[i]; iw,ih=ICON_SIZE[key]
        # Icons overlap box top border as in originals; SAME margins both rows (reciprocal): through box+container
        # rotations the top-row icon lands exactly where the bottom-row icon sits in upright levels.
        _imt=f"margin-top:{ {'defense':-8,'speed':-9,'attack':-5,'range':-5}[key] }px;"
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
    s+=f'<div class="heartwrap" style="left:84px;top:497px"><img src="{ICONS["health"]}"><span class="heartnum">{b["hp"]}</span></div>'  # hero heart at monster spot's TOP-RIGHT (Director 2026-12-26, undoing the earlier deliberate-left placement): original heart spot right of the bottom figure
    def _mk(d): return ''.join(f'<span style="color:{c};margin-left:{0 if i==0 else 8}px">{v}</span>' for i,(v,c) in enumerate(d['markers']))  # per-stat colors; tight spacing matched to originals (stat starts ~21px apart, was 26-28px)
    s+=f'<div class="tilenum corner-nums" style="left:28px;top:560px">{_mk(b)}</div>'  # glyphs ~562-574: inside game crop (~579), clear of clipped bottoms
    s+=f'<div class="tilenum corner-nums" style="left:337px;top:17px;transform:rotate(180deg);transform-origin:center">{_mk(t)}</div>'  # top markers: opponent frame is rotated 180, so 'drop away from monster' = UP here (Director correction); +2 design = 2px up in rotated levels 1-2 (Director)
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
    pool=POOLS[face]  # no tile rotation: baked bevel shading must stay on its authored edge
    for r in range(5):
        for c in range(5):
            kind=grid[r][c]
            if kind=='floor':
                opts=[v for v in range(len(pool['floor'])) if v!=chosen.get((r,c-1)) and v!=chosen.get((r-1,c))] or list(range(len(pool['floor'])))
                vi=rng.choice(opts); chosen[(r,c)]=vi; _src=pool['floor'][vi]
            else:
                _src=pool[kind]
            tiles+=f'<img class="tile" style="left:{30+c*74}px;top:{112+r*74}px" src="{_src}">'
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
.heartnum{{position:absolute;inset:0;text-align:center;line-height:21px;padding-right:3px;color:#fff;font-size:11px;text-shadow:1px 0 #000,-1px 0 #000,0 1px #000,0 -1px #000,1px 1px #000,-1px -1px #000,1px -1px #000,-1px 1px #000}}  /* line-height/text-align center (flex span centering failed); digit sits upper-centre of heart as in originals */
.corner-nums{{letter-spacing:0}}  /* markers share .tilenum wholesale (size/outline/shadows) — Director */
.tilenum{{position:absolute;font-size:12px;line-height:1;padding:1px 3px;margin:-1px -3px;background:rgba(20,12,6,.20);border-radius:3px;box-shadow:1px 1px 5px rgba(0,0,0,.55);text-shadow:1px 0 #000,-1px 0 #000,0 1px #000,0 -1px #000,1px 1px #000,-1px -1px #000,1px -1px #000,-1px 1px #000,2px 2px 0 rgba(0,0,0,.45)}}
</style><div class="card">
{tiles}{boxes(face,True)}{boxes(face,False)}{portrait(face)}{numerals(face)}
</div>'''
    p=os.path.join(OUT,f'card-{face}-v02.html'); open(p,'w').write(html); print('wrote',p)
for f in ['a','b']: build(f)
