import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors6")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
REF1="design/dungeon/successors/tiles3/bfloor5-mold.png"
REF2="design/dungeon/originals/plain-b.png"
REF3="design/dungeon/originals/stairs.png"

EDGE=("TILE EDGE TREATMENT - CRITICAL, apply exactly as in reference 2 (plain-b), to the outer perimeter of this tile: "
 "the tile is a STANDALONE SQUARE SLAB with LIGHTLY ROUNDED CORNERS (corner radius about 5-7% of tile width) and its own DEFINED EDGES visible all around: "
 "a PALE HIGHLIGHT RIM/BEVEL (one or two pixels wide, clearly lighter than the stone) running along the RIGHT inner edge and the BOTTOM inner edge, "
 "and DARKER SHADING along the TOP inner edge and the LEFT inner edge. "
 "The extreme corners outside the rounded corners are very dark. The slab fills almost the whole frame but must read as one square tile-object with these edges "
 "against both dark and light neighbours - this edge rim must survive at very small tile size, do NOT fade it into the stone, do NOT let cracks or mold break the rim at the right/bottom edges. "
 "Take ONLY this edge treatment from reference 2: do NOT copy its brown/tan palette and do NOT copy its crack pattern.")

COMMON_FLOOR=("16-bit pixel art dungeon floor tile, top-down view: plain stone floor tile only, single flat surface, freshly drawn at the same rough pixel scale as reference 1. "
 "REFERENCES: reference 1 (bfloor5-mold) is the COMPOSITION AND COLOUR FAMILY template - its layered grey composition: light upper-right, dark toward the bottom, broad irregular light/dark value patches, moderate cracks, calm stone, not busy. Keep that layered composition clearly. "
 "COLOUR FAMILY: mid-grey weathered stone like reference 1 (cool medium grey base, wide value range from pale grey upper-right down to deep grey at the bottom). "
 "Absolutely NO brown, tan, beige or sandy colours anywhere. "
 + EDGE + " "
 "CRACKS MODERATE: one or two main branching dark cracks with a few forks, clearly readable, large calm stone between them, never a dense network. "
 "SPECKLING/DOTS LOCALIZED ONLY: pit/speckle dots concentrated in 2-3 areas only, never uniform speckle over the whole tile. "
 "MOLD INCREASED - CLEARLY VISIBLE, SPOTTY NOT BLANKET: much more mold than reference 1 (reference 1 has too little): numerous discrete irregular mottled dull moss-green patches "
 "(clearly green, roughly #5a7038 to #6d7f3f, never neon, never a grey-green wash, never a uniform fill), each patch several pixels wide with ragged borders, "
 "sitting in the cracks at forks and along their length AND as separate spots along the tile edges/corners (inside the edge rim, not covering it). "
 "Patches must remain SEPARATE spots with clean grey stone between them - spotty, never merged into a blanket, colony or all-over green wash. Most of the tile remains layered grey stone. "
 "NOT BUSY overall - comic shorthand, odd patching, clean calm stone between marks. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame other than the tile edge treatment described.")

SAMPLES={
 "cracks": ("cracks-mold-edge", REF1, REF2,
   COMMON_FLOOR+" VARIANT 'CRACKS': cracks are the priority element but MODERATE in count - two main dark branching cracks with forks (invent a NEW layout different from all references and the other tiles: e.g. one crack entering from the top edge and bent toward the right, one shorter diagonal crack in the lower-left half, a few short forks). Cracks clearly dark and readable at small size, never hairline. "
   "MOLD VISIBLE AND INCREASED: many discrete dull green patches several pixels wide nestled in cracks at forks and along cracks, plus a few separate patches along edges/corners - roughly 5-7% of the surface, spotty only, clean stone between patches. "
   "DOTS SUBORDINATE AND LOCALIZED: grey pit/speckle dots in only 1-2 localized clusters. TRACE CHALK: at most a faint pale smudge in one small spot."),
 "mold": ("mold-first-mold-edge", REF1, REF2,
   COMMON_FLOOR+" VARIANT 'MOLD': mold is the priority element - THE MOST MOLD OF THE SET - and must be UNMISTAKABLY VISIBLE as green patches at very small tile size, not specks and not a grey-green wash: "
   "MANY irregular mottled dull moss-green patches (clearly green, roughly #5a7038 to #6d7f3f), each patch several pixels wide with ragged borders, growing in the cracks at forks and along their length, spilling slightly onto stone beside cracks, "
   "AND as numerous discrete spots along one or two edges and corners (inside the edge rim). Covering roughly 8-12% of the surface in SEPARATE spots with clean grey stone between every patch - spotty and blotchy, never merged into a blanket or colony, most of the tile still clean layered grey stone. "
   "Invent a NEW moderate crack layout different from all references and the other tiles: one sweeping branching crack across the upper-left to centre with two short offshoots, plus one short separate crack near a corner. "
   "DOTS SUBORDINATE AND LOCALIZED: grey pits/speckles in only 1-2 small localized clusters."),
 "dots": ("dots-mold-edge", REF1, REF2,
   COMMON_FLOOR+" VARIANT 'DOTS': localized dot-cluster texture is the priority element: "
   "dense clusters of tiny grey pits/speckles (slightly darker and slightly lighter grey only) concentrated in 2-3 distinct areas ONLY (e.g. one cluster near the upper-left, one near the lower-right, a smaller one mid-right), readable instantly at small size as speckled patches, with completely clean stone everywhere else - never uniform speckle over the whole tile. "
   "Invent a NEW moderate crack layout different from all references and the other tiles: two medium branching cracks in separate halves. "
   "MOLD VISIBLE AND INCREASED: many discrete dull green patches several pixels wide in a few cracks and along edges - roughly 5-7% of the surface, spotty only. TRACE CHALK: at most one tiny pale spot."),
 "chalk": ("chalk-mold-edge", REF1, REF2,
   COMMON_FLOOR+" VARIANT 'CHALK': white chalky patches are the priority element: "
   "pale whitish-grey dusty chalky patches, visibly lighter and matte against the stone, in one or two odd localized areas only (e.g. a chalky patch hugging one stretch of crack in one corner and a smaller chalky smudge near the opposite edge), ragged and irregular, a few percent of the surface, never an all-over lightening, never white paint strokes. "
   "Invent a NEW moderate crack layout different from all references and the other tiles: one dominant bent zigzag crack plus two short side branches. "
   "MOLD VISIBLE AND INCREASED: discrete dull green spots several pixels wide nestled in cracks and a few along edges - roughly 4-6% of the surface, spotty only. "
   "DOTS SUBORDINATE AND SPARSE: a few tiny grey pits in one small localized cluster only, clean stone elsewhere."),
 "stairs": ("stairs-grey-mix", REF1, REF2, REF3,
   "16-bit pixel art dungeon STAIRS tile, top-down view, filling the entire square frame: a grey stone staircase only, freshly drawn at the same rough pixel scale as the references. "
   "REFERENCES: reference 1 (bfloor5-mold) gives the grey stone family and layered value composition (light upper-right, dark toward the bottom, broad value patches). "
   "Reference 3 (original stairs) gives ONLY the stairs motif and layout: a diagonal flight of tall narrow step slabs - each step a tall vertical rectangular slab - successive slabs stepping down (descending from upper-right toward lower-left, like reference 3), with dark joints/shadow lines between slabs and a pale highlight on each slab's leading edge. Do NOT copy reference 3's brown/tan palette. "
   "Reference 2 (plain-b) gives ONLY the tile edge treatment below. "
   "COLOUR FAMILY: grey/blackish weathered stone in the reference-1 family (cool greys, wide value range, paler step tops, darker joints and lower areas). Absolutely NO brown, tan, beige or sandy colours anywhere. "
   + EDGE + " "
   "MIX OF ELEMENTS ON THE STEPS: thin dark CRACKS in several step slabs; pale whitish-grey CHALK patches (dusty, matte, visibly lighter than stone) in one or two localized areas on steps; "
   "GREEN MOLD/MOSS spots clearly visible: numerous discrete irregular mottled dull moss-green patches (clearly green, roughly #5a7038 to #6d7f3f, never neon) several pixels wide, growing in the joints between steps, in cracks, and along the tile edges (inside the edge rim) - roughly 5-8% of the surface, separate spots with grey stone between, never a blanket. "
   "Highlights on the step edges (each slab's front edge paler). NOT BUSY - comic shorthand, clean stone between marks. "
   "No numbers, no text, no symbols, no objects, no monsters, no walls, no border frame other than the tile edge treatment described. Top-down full-bleed 74x74 module."),
}
RETRY_NOTE=(" RETRY NOTE - previous attempt failed checks. Fix specifically: (1) MOLD must be clearly visible green patches several pixels wide in cracks/joints AND along edges - spotty separate patches, not faint specks in cracks only, not a blanket; "
 "(2) TILE EDGE must read as a standalone square slab: lightly rounded corners with dark extreme corners, a continuous PALE HIGHLIGHT RIM along the RIGHT and BOTTOM inner edges, DARKER SHADING along TOP and LEFT edges, all visible at small size; "
 "(3) keep layered grey composition (pale upper-right, dark toward bottom), moderate cracks, localized speckling only, no tan/brown anywhere, not busy.")
CEILING=0.40
if len(sys.argv)<3:
    print("usage: gen.py <cracks|mold|dots|chalk|stairs> <attempt>"); sys.exit(2)
name=sys.argv[1]; attempt=sys.argv[2]
if name not in SAMPLES: print("bad sample"); sys.exit(2)
label,ref1,ref2=SAMPLES[name][0],SAMPLES[name][1],SAMPLES[name][2]
ref3=SAMPLES[name][3] if len(SAMPLES[name])==5 else None
prompt=SAMPLES[name][-1]
if attempt!="1":
    prompt+=RETRY_NOTE
    if name=="stairs": prompt+=" STAIRS RETRY SPECIFIC: the staircase motif must match reference 3 - tall vertical step slabs stepping down diagonally with dark joints between slabs; do not draw horizontal floorboards or a flat cracked floor."
    if name=="dots": prompt+=" DOTS RETRY SPECIFIC: previous dot clusters were too faint to read. Make 2-3 dot clusters BOLD and UNMISTAKABLE: tight dense clusters of clearly contrasting dark-and-light grey pits, each cluster a distinct speckled patch readable instantly at very small tile size, in 2-3 areas only with clean stone elsewhere; also make cracks clearly DARK so they read at small size."
    if name=="chalk": prompt+=" CHALK RETRY SPECIFIC: previous chalk was indistinguishable from the pale upper-right light layer. Make the chalk UNMISTAKABLE and distinct from that layer: clearly WHITER, matte dusty whitish-grey patches (near-white against the grey stone) in 1-2 localized ragged areas, e.g. a chalky patch hugging a crack stretch and a smaller chalk smudge near an edge - visibly chalky at small size, never an all-over lightening."
    if name=="mold": prompt+=" MOLD RETRY SPECIFIC: previous mold was visible but barely more than the other tiles and concentrated in one corner. Make this tile CLEARLY THE MOST MOLD OF THE SET: many more discrete dull green patches spread through cracks AND along edges/corners on several sides (top, left, right, bottom), each patch several pixels wide, separate spots with clean grey stone between - roughly 9-13% coverage, spotty, never a merged blanket."
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor6-*-meta.json"))+sorted(WORK.glob("bstairs-*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}", flush=True)
prefix="bstairs-grey" if name=="stairs" else f"bfloor6-{name}"
tile_metas=[m for m in metas if m.startswith(f"{prefix}-") or m.startswith(f"{prefix}")]
# count real attempts for this tile only (meta files named prefix-...-meta.json / prefix-retry...)
tile_metas=[m for m in metas if m.startswith(prefix)]
if len(tile_metas)>=2:
    print(f"STOP tile {name} already has {len(tile_metas)} attempts (max 2): {tile_metas}"); sys.exit(2)
if total+0.055>CEILING:
    print(f"STOP projected breach: prior=${total:.6f} + est 0.048 > ${CEILING}"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-{prefix}{suffix}.png"
meta_path=WORK/f"{prefix}{suffix}-meta.json"
if out.exists():
    print(f"STOP raw already exists {out}"); sys.exit(2)
refs_paths=[ref1,ref2]+([ref3] if ref3 else [])
refs=[]
for p in refs_paths:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"{prefix}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":refs_paths,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
print(f"CALL tile={name} ({label}) attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code; err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"{prefix}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":name,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1)); sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":name,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":refs_paths}
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
print(json.dumps({k:meta.get(k) for k in ("status","cost","running_total_cost")},indent=1), flush=True)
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
