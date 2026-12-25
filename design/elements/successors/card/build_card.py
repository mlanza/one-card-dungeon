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
FLIP=True
TILES='../monsters/gen-trials/tiles/'
TILES2='../monsters/gen-trials/tiles2/'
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
      ["plain-a","plain-a","plain-a","plain-a","plain-a"]],
}
TILEIMG={'plain-a':TILES+'plain-a-sunburst.png','stone':TILES+'stone-block-sunburst.png','stairs':TILES+'stairs-sunburst.png','plain-b':TILES+'plain-b-sunburst.png','brick':TILES+'brick-wall-v2-sunburst.png'}
RAISED={'stone','brick'}
PLAIN_VARIANTS=[TILES+'plain-a-sunburst.png',TILES+'plain-a-v2-sunburst.png',TILES+'plain-a-v3-sunburst.png']  # (r+c)%3 rotation: orthogonal neighbours always differ
FACES={
 'a':{ # top monster = Tier1 beholder (spider slot) stats spd5 atk4 def4 rng3 hp2; bottom = Tier3 cave troll, hero nums as printed
   'top':{'sprite':MON+'beholder-sunburst-sprite.png','nat':(56,62),'box':(80,80),'dx':-15,'hp':2,'nums':[5,4,4,3]},
   'bottom':{'sprite':MON+'cavetroll-sunburst-sprite.png','nat':(64,64),'box':(72,72),'xoff':16,'heartx':18,'hp':5,'nums':[3,7,7,2],'corner':'3 7 11'},
 },
 'b':{
   'top':{'sprite':MON+'gpt-image-2.6-sunburst-sprite.png','nat':(56,62),'box':(70,84),'dx':-20,'hp':3,'nums':[4,5,4,4]},
   'bottom':{'sprite':MON+'chimera-sunburst-sprite.png','nat':(72,60),'box':(90,75),'margin':20,'xoff':8,'dx':-10,'dy':10,'hp':5,'nums':[5,5,5,5],'corner':'4 8 12'},
 },
}
ICONS={'speed':ICO+'speed-sunburst.png','attack':ICO+'attack-sunburst.png','defense':ICO+'defense-sunburst.png','range':ICO+'range-sunburst-v2.png','health':ICO+'health-sunburst.png'}
ORDER=['speed','attack','defense','range']  # upright reading order of ability boxes
# tile-edge numerals: (row, col, css-position-key, value, color)  positions: tl tc tr ml mr bl bc br (tile-local)
NUMERALS={
 'a':[(1,2,'tc','11','#e03a2f'),(1,4,'tc','11','#e03a2f'),(2,1,'ml','5','#4caf50'),(2,3,'ml','7','#e06ab0'),(2,5,'mr','3','#e8c832'),(3,1,'bl','6','#3fa7d6'),(3,3,'br','6','#3fa7d6'),(3,5,'tr','11','#e03a2f'),(4,1,'ml','1','#cfcfcf'),(4,5,'tr','7','#e06ab0'),(5,3,'bc','1','#cfcfcf'),(5,4,'bc','5','#4caf50'),(5,5,'br','6','#3fa7d6')],
 'b':[(1,2,'tc','4','#e8c832'),(1,4,'tc','8','#e06ab0'),(1,5,'mr','9','#4caf50'),(2,1,'ml','12','#e03a2f'),(2,3,'tl','12','#e03a2f'),(3,1,'ml','12','#e03a2f'),(3,5,'mr','10','#3fa7d6'),(4,3,'bc','10','#3fa7d6'),(4,4,'bc','9','#4caf50'),(4,5,'mr','2','#cfcfcf'),(5,1,'bl','10','#3fa7d6'),(5,2,'tc','8','#e06ab0'),(5,3,'bc','2','#cfcfcf'),(5,4,'bc','9','#4caf50')],
}
POS={'tl':(3,3),'tc':(26,3),'tr':(52,3),'ml':(3,31),'mr':(52,31),'bl':(3,58),'bc':(26,58),'br':(52,58)}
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
    for i,key in enumerate(ORDER):
        x=(38+i*74) if top else (105+i*74); y=20 if top else 496
        s+=f'<div class="box" style="left:{x}px;top:{y}px;{rot}"><img class="icon" src="{ICONS[key]}"><div class="num">{d["nums"][i]}</div></div>'
    return s
def fit(d):
    w0,h0=d['nat']; bw,bh=d['box']; sc=min(bw/w0,bh/h0); return round(w0*sc),round(h0*sc)
def portrait(face):
    t=FACES[face]['top']; b=FACES[face]['bottom']
    tw,th=fit(t); bw,bh=fit(b)
    s=f'<img class="mon" style="left:{431-14-tw+t.get("dx",0)}px;top:22px;width:{tw}px;height:{th}px;transform:rotate(180deg)" src="{t["sprite"]}">'
    # monster-side heart: rotated 180 (opposing player), tucked below-left of portrait
    s+=f'<div class="heartwrap" style="left:{431-14-tw-20+0}px;top:{22+th-24}px;transform:rotate(180deg)"><img src="{ICONS["health"]}"><span class="heartnum">{t["hp"]}</span></div>'
    s+=f'<img class="mon" style="left:{30+b.get("dx",0)}px;top:{490+b.get("dy",0)}px;width:{bw}px;height:{bh}px" src="{b["sprite"]}">'
    # hero-side heart: upright, overlapping portrait's top-right shoulder
    s+=f'<div class="heartwrap" style="left:18px;top:492px"><img src="{ICONS["health"]}"><span class="heartnum">{b["hp"]}</span></div>'
    cols=['#e8c832','#e06ab0','#e03a2f']
    cn=''.join(f'<span style="color:{cols[i%3]}">{ch}</span>' for i,ch in enumerate(b.get('corner','').replace(' ','')))
    s+=f'<div class="corner-nums" style="left:12px;top:{600-26}px">{cn}</div>'
    return s
def numerals(face):
    s=''
    for r,c,pos,val,col in NUMERALS[face]:
        x,y=30+(c-1)*74+POS[pos][0],112+(r-1)*74+POS[pos][1]
        s+=f'<div class="tilenum" style="left:{x}px;top:{y}px;color:{col}">{val}</div>'
    return s
def build(face):
    grid=GRIDS[face]; tiles=''; rng=random.Random(SEED+(0 if face=='a' else 1000)); chosen={}
    for r in range(5):
        for c in range(5):
            _rot=''
            if grid[r][c]=='plain-a':
                opts=[v for v in range(3) if v!=chosen.get((r,c-1)) and v!=chosen.get((r-1,c))] or [0,1,2]
                vi=rng.choice(opts); chosen[(r,c)]=vi; _src=PLAIN_VARIANTS[vi]; _rot=''  # no rotation: baked shading must stay on its authored edge
            else:
                _src=TILEIMG[grid[r][c]]
            tiles+=f'<img class="tile" style="left:{30+c*74}px;top:{112+r*74}px;{_rot}" src="{_src}">'
    html=f'''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}} body{{background:#000;display:flex;justify-content:center}}
.card{{position:relative;width:431px;height:600px;background:#000;overflow:hidden;{'transform:rotate(180deg);' if FLIP else ''}font-family:'Press Start 2P',monospace}}
.tile{{position:absolute;width:74px;height:74px}}
.shadow{{position:absolute;width:74px;height:74px}}
.box{{position:absolute;width:64px;height:72px;background:#050505;border:2px solid rgba(170,170,185,0.22);border-radius:8px;text-align:center}}
.box .icon{{width:58px;height:44px;object-fit:contain;margin-top:-10px}}
.box .num{{color:#fff;font-size:30px;margin-top:2px;line-height:1}}
.mon{{position:absolute}}
.hp{{position:absolute;font-size:11px}}
.heartwrap{{position:absolute;width:28px;height:27px}}
.heartwrap img{{width:28px;height:27px;display:block}}
.heartnum{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:11px;text-shadow:1px 0 #000,-1px 0 #000,0 1px #000,0 -1px #000,1px 1px #000,-1px -1px #000,1px -1px #000,-1px 1px #000}}
.corner-nums{{position:absolute;font-size:10px;letter-spacing:2px}}
.tilenum{{position:absolute;font-size:10px}}
</style><div class="card">
{tiles}{shadow_imgs(grid)}{boxes(face,True)}{boxes(face,False)}{portrait(face)}{numerals(face)}
</div>'''
    p=os.path.join(OUT,f'card-{face}-v01.html'); open(p,'w').write(html); print('wrote',p)
for f in ['a','b']: build(f)
