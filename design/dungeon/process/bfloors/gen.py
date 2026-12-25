import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
REFS_PATHS=[
 "design/dungeon/originals/plain-b.png",
 "design/dungeon/originals/plain-a.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain cracked stone floor tile only, single flat surface. "
 "Take ONLY the crack layout family and rough pixel scale from the reference tiles, freshly drawn. "
 "Completely change the palette away from the references: absolutely NO brown, tan, beige or sandy colours anywhere. "
 "EVEN FLAT LIGHTING across the whole tile, uniform and shadowless: no cast shadows, no vignette, no beveled shading, no highlight modelling. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame.")
SAMPLES={
 "1": ("subtle", COMMON+" Colour and character: DARK CHARCOAL-GREY cracked stone (deep cool grey, roughly #383d40 stone with slightly lighter grey facets), "
        "visible fine pitting and weathering texture, thin dark crack lines. "
        "GREEN MOLD IS SUBTLE BUT CLEARLY VISIBLE AT SMALL TILE SIZE: numerous small muted sage/olive-green mold patches, each several pixels wide, "
        "clustered along and spilling slightly out of the crack lines, covering roughly 3-5% of the surface, plus a faint dusty darkening along the tile edges. "
        "Mold must not cover the surface; most of the tile is plain grey stone, but the green patches in the cracks must still read clearly when the tile is shrunk very small - do not make them pinhead specks. "
        "Mold colour is dull mossy green, irregular and mottled, never neon, never uniform."),
 "2": ("patches", COMMON+" Colour and character: MID GREY weathered stone (cool medium grey, roughly #6a6e6d stone with lighter and darker grey facets), "
        "stronger surface texture with clear pitting, chips and weathering spots, thin dark crack lines. "
        "GREEN MOLD PATCHES ARE LARGER AND CLEARLY VISIBLE: irregular mottled muted forest-green mold patches growing out of the cracks "
        "and creeping along the tile edges, especially the bottom edge and right edge. Patches are blotchy and uneven with soft ragged borders, "
        "dull mossy green mixed with darker green, never neon, never a uniform flat green fill."),
 "3": ("colonies", COMMON+" Colour and character: NEAR-BLACK SLATE stone (very dark cool charcoal-black, roughly #1f2224 stone with dark grey facets), "
        "crumbly heavy texture, strong pitting and rough weathered surface, thin darker crack lines. "
        "GREEN MOLD IS BOLD: the most mold of the three - irregular colonies of dull deep-green mold along the tile edges and spreading out of the cracks, "
        "plus blackened damp dark areas around the colonies. Mold is mottled and blotchy, deep moss green mixing into near-black damp patches, "
        "never neon, never uniform."),
}
if len(sys.argv)<3:
    print("usage: gen.py <1|2|3> <attempt>"); sys.exit(2)
sample=sys.argv[1]; attempt=sys.argv[2]
if sample not in SAMPLES: print("bad sample"); sys.exit(2)
label,prompt=SAMPLES[sample]
KEY=os.environ["OPENROUTER_API_KEY"]
# budget accounting from all meta files under WORK
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor-sample*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}")
if total>=0.25:
    print("STOP budget ceiling $0.25"); sys.exit(2)
# also guard: do not start a call that would clearly breach ceiling on expected cost
if total+0.06>0.25 and total>0:
    # still allow only if this appears to be a first-attempt essential call and total is well under? use strict stop
    print(f"STOP projected breach: prior=${total:.6f} + est 0.045 > ceiling headroom guard"); 
    # Allow if total < 0.18 (room for one more at expected cost)
    if total>=0.18:
        sys.exit(2)
    print("proceeding: prior < 0.18, expected cost fits")
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-bfloor-sample{sample}{suffix}.png"
meta_path=WORK/f"bfloor-sample{sample}{suffix}-meta.json"
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"bfloor-sample{sample}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
print(f"CALL sample={sample} ({label}) attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code
    err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"bfloor-sample{sample}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1))
    sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":REFS_PATHS}
print(json.dumps(meta,indent=1), flush=True)
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
if data.get("data"):
    item=data["data"][0]; raw=None
    if item.get("b64_json"): raw=base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as ir: raw=ir.read()
    if raw:
        out.write_bytes(raw); im=Image.open(out); im.load()
        meta.update({"raw_size":list(im.size),"raw_mode":im.mode,"raw_bytes":len(raw),"raw_path":str(out)})
        meta_path.write_text(json.dumps(meta,indent=1))
        print(f"saved {out} {im.size} {im.mode} {len(raw)}B total=${total:.6f}", flush=True)
    else: print(f"NO IMAGE BYTES keys={list(item.keys())}", flush=True)
else: print(f"NO DATA {json.dumps(data)[:2000]}", flush=True)
print(f"RUNNING TOTAL cost=${total:.6f}")
