import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors5")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
REFS_PATHS=[
 "design/dungeon/successors/tiles/plain-a-v3.png",
 "design/dungeon/successors/tiles3/bfloor2-sample2.png",
 "design/dungeon/successors/tiles3/bfloor4-mold.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain stone floor tile only, single flat surface, freshly drawn at the same rough pixel scale as the references. "
 "REFERENCES: use reference 1 (the tan tile) ONLY as a COMPOSITION AND LIGHTING TEMPLATE - its layers of depth, light in the upper right, "
 "shading near the bottom, patches of variation throughout, and its balanced MODERATE crack count. Do NOT copy reference 1's tan/brown palette "
 "and do NOT copy its exact crack pattern. Use reference 2 ONLY for its mid-grey stone family. Reference 3 is for its crack character only. "
 "COLOUR FAMILY: mid-grey weathered stone in the reference-2 family (cool medium grey, roughly #6a6e6d base) - NOT the original brown, NOT charcoal, NOT near-black. "
 "Absolutely NO brown, tan, beige or sandy colours anywhere. "
 "LAYERS OF DEPTH ARE REQUIRED - THIS TILE MUST NOT BE FLAT OR SINGLE-VALUE: broad patches of LIGHT grey and DARK grey across the tile, "
 "like reference 1's value structure translated into greys: lightest pale-grey area in the UPPER RIGHT, shading gradually DARKER toward the BOTTOM of the tile, "
 "with broad irregular light and dark value patches (light shades and darker shades in large soft-edged regions, a wide value range from pale grey highlights "
 "down to deep grey shade at the bottom) - clearly visible depth, not a uniform flat grey fill. "
 "CRACKS MODERATE: FEWER cracks than reference 2 - about reference 1's crack count: one or two main branching dark cracks with a few forks, "
 "cracks clearly readable but with large calm stone between them; never a dense crack network. "
 "SPECKLING/DOTS LOCALIZED ONLY: pit/speckle dots concentrated in 2-3 areas only, never uniform speckle spread over the whole tile. "
 "GREEN MOLD VISIBLE BUT SPOTTY ON EVERY TILE: dull moss green (clearly greener than the stone, roughly #5a7038 to #6d7f3f, never neon, never grey-green wash), "
 "in discrete irregular mottled spots several pixels wide sitting in cracks and along edges - visible patches, not pinhead specks and not a blanket: "
 "most of the tile remains grey stone, mold is spots only. "
 "NOT BUSY overall - comic shorthand, odd patching, clean calm stone between marks. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame.")
SAMPLES={
 "cracks": ("cracks-layered", COMMON+" VARIANT 'CRACKS': cracks are the priority element but MODERATE in count - fewer than reference 2, like reference 1: "
        "two main dark branching cracks with forks (invent a NEW layout different from all references and the other tiles in this set: e.g. one crack entering from the top edge and bent toward the right, "
        "one shorter diagonal crack in the lower-left half, a few short forks). Cracks clearly dark and readable at small size, never hairline. "
        "LAYERING STRONGEST HERE together with the cracks: pronounced lightest area upper-right grading to deepest grey shading at the bottom, broad light and dark value patches throughout. "
        "MOLD SUBORDINATE BUT VISIBLE: small dull green spots (several pixels wide each) nestled in a few cracks at forks, spotty only. "
        "DOTS SUBORDINATE AND LOCALIZED: grey pit/speckle dots in only 1-2 localized clusters. TRACE CHALK: at most a faint pale smudge in one small spot."),
 "mold": ("mold-layered", COMMON+" VARIANT 'MOLD': mold is the priority element and must be UNMISTAKABLY VISIBLE as green patches, not specks and not a grey-green wash: "
        "irregular mottled dull moss-green patches (clearly green, roughly #5a7038 to #6d7f3f), each patch several pixels wide with ragged borders, "
        "growing in the cracks at forks and along their length AND as discrete spots along one or two edges (e.g. bottom edge and a corner), "
        "between faint and dense - spotty patches covering roughly 3-5% of the surface, never merged into a blanket or colony, most of the tile clean layered grey stone. "
        "Invent a NEW moderate crack layout different from all references and the other tiles: one sweeping branching crack across the upper-left to centre with two short offshoots, "
        "plus one short separate crack near a corner. LAYERED composition as in the common description: pale upper-right, darker toward the bottom, broad light/dark patches. "
        "DOTS SUBORDINATE AND LOCALIZED: grey pits/speckles in only 1-2 small localized clusters."),
 "dots": ("dots-layered", COMMON+" VARIANT 'DOTS': localized dot-cluster texture is the priority element: "
        "dense clusters of tiny grey pits/speckles (slightly darker and slightly lighter grey only) concentrated in 2-3 distinct areas ONLY "
        "(e.g. one cluster near the upper-left, one near the lower-right, a smaller one mid-right), readable instantly at small size as speckled patches, "
        "with completely clean stone everywhere else - never uniform speckle over the whole tile. "
        "LAYERED composition strong here: wide light patches (especially upper-right) and wide dark patches (especially toward the bottom), broad value range. "
        "Invent a NEW moderate crack layout different from all references and the other tiles: two medium branching cracks in separate halves. "
        "MOLD VISIBLE IN CRACKS: dull green spots several pixels wide in a few cracks, spotty only. TRACE CHALK: at most one tiny pale spot."),
 "chalk": ("chalk-layered", COMMON+" VARIANT 'CHALK': white chalky patches are the priority element: "
        "pale whitish-grey dusty chalky patches, visibly lighter and matte against the stone, in one or two odd localized areas only "
        "(e.g. a chalky patch hugging one stretch of crack in one corner and a smaller chalky smudge near the opposite edge), ragged and irregular, "
        "a few percent of the surface, never an all-over lightening, never white paint strokes. "
        "LAYERED composition strongest light/dark contrast in the set: brightest pale area in the upper-right, deepest dark-grey shading toward the bottom, broad light and dark patches throughout - wide value range like reference 1. "
        "Invent a NEW moderate crack layout different from all references and the other tiles: one dominant bent zigzag crack plus two short side branches. "
        "MOLD VISIBLE: small dull green spots several pixels wide nestled in cracks, spotty only, a few spots total. "
        "DOTS SUBORDINATE AND SPARSE: a few tiny grey pits in one small localized cluster only, clean stone elsewhere."),
}
RETRY_NOTE=(" RETRY NOTE - previous attempt failed the Director's checks: it was too FLAT/single-value and lacked reference 1's layers. "
 "This time make the layered depth UNMISTAKABLE: lightest pale grey in the upper right, broad light-grey patches, grading to clearly darker deep-grey "
 "shading toward the bottom, wide value range across large patches (not a flat uniform grey). Keep cracks MODERATE (fewer than reference 2, like reference 1), "
 "speckle/dots ONLY in localized clusters never uniform, and any mold as clearly GREEN dull moss spots several pixels wide in cracks/edges - visible, spotty, never a blanket, never faint grey-green specks.")
CEILING=0.35
if len(sys.argv)<3:
    print("usage: gen.py <cracks|mold|dots|chalk> <attempt>"); sys.exit(2)
name=sys.argv[1]; attempt=sys.argv[2]
if name not in SAMPLES: print("bad sample"); sys.exit(2)
label,prompt=SAMPLES[name]
if attempt!="1":
    prompt+=RETRY_NOTE
    if name=="dots": prompt+=(" DOTS RETRY SPECIFIC: the previous attempt's dot clusters were too faint and did not read. Make 2-3 dot clusters BOLD and UNMISTAKABLE: tight dense clusters of clearly contrasting dark-and-light grey pits, each cluster a distinct speckled patch readable instantly at very small tile size, in 2-3 areas only with clean stone elsewhere; also make the cracks clearly DARK (not pale grey) so they read at small size.")
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor5-*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}", flush=True)
tile_metas=[m for m in metas if m.startswith(f"bfloor5-{name}")]
if len(tile_metas)>=2:
    print(f"STOP tile {name} already has {len(tile_metas)} attempts (max 2): {tile_metas}"); sys.exit(2)
if total+0.055>CEILING:
    print(f"STOP projected breach: prior=${total:.6f} + est 0.048 > ${CEILING}"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-bfloor5-{name}{suffix}.png"
meta_path=WORK/f"bfloor5-{name}{suffix}-meta.json"
if out.exists():
    print(f"STOP raw already exists {out}"); sys.exit(2)
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"bfloor5-{name}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
print(f"CALL tile={name} ({label}) attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code; err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"bfloor5-{name}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":name,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1)); sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":name,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":REFS_PATHS}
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
