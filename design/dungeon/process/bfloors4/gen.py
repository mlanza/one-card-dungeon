import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors4")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
# REFERENCES IN ORDER: 1 = round-2 B (best prior: grey family, crack richness, dot texture language)
# 2 = round-1 Sample 2 (mold presence habit only, at much reduced density)
REFS_PATHS=[
 "design/dungeon/successors/tiles3/bfloor2-sample2.png",
 "design/dungeon/successors/tiles3/bfloor-sample2.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain cracked stone floor tile only, single flat surface, freshly drawn at the same rough pixel scale as the references. "
 "COLOUR FAMILY: follow reference 1 ONLY for its mid-grey weathered stone value and texture (cool medium grey, roughly #6a6e6d stone "
 "with lighter and darker grey facets). Do NOT darken toward charcoal or black, do NOT use the original brown palette. "
 "Absolutely NO brown, tan, beige or sandy colours anywhere. "
 "OVERALL CHARACTER - NOT BUSY, comic-shorthand: marks at points only, clean stone between them, like drawing some bricks on a house, not all the bricks. "
 "Most of the tile stays calm, clean plain mid-grey stone. Every texture element is LOCALIZED, never spread evenly or uniformly over the whole tile. "
 "MOLD GENERAL RULE: dull mossy/sage green, irregular and mottled, never neon, never a uniform flat fill. "
 "Total mold this set stays between reference 1 (too faint) and reference 2 (far too dense) - closer to reference 1, with clearly visible spots. "
 "EVEN FLAT LIGHTING across the whole tile, uniform and shadowless: no cast shadows, no vignette, no beveled shading, no highlight modelling. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame.")
SAMPLES={
 "cracks": ("cracks-first", COMMON+" VARIANT 'cracks first' - CRACKS ARE THE PRIORITY ELEMENT on this tile: "
        "the boldest, most varied crack network of the set, like reference 1's crack richness but a NEW invented layout DIFFERENT from both references and the other tiles: "
        "several long dark branching cracks meeting near the centre forming rough polygonal joints, with forks and short branches reaching toward several corners. "
        "Cracks are thick-enough, clearly dark and high-contrast, reading instantly at very small tile size - never hairline-thin. "
        "MOLD SUBORDINATE AND TINY: only tiny dull green growth sitting inside a few of the cracks (a few small specks/clusters at forks, well under 1% of the surface), "
        "clearly green but pin-small accents in the cracks - no mold patches, no edge mold. "
        "DOTS SUBORDINATE AND LOCALIZED: grey pit/speckle dots in only a couple of small localized clusters in separate areas (e.g. near one corner and near the centre-left), "
        "darker/lighter grey only, NOT spread uniformly over the tile, clean stone elsewhere. "
        "NO chalk, no pale whitish patches anywhere on this tile."),
 "mold": ("mold-spots-first", COMMON+" VARIANT 'mold spots first' - MOLD SPOTS ARE THE PRIORITY ELEMENT on this tile: "
        "invent a NEW moderate crack layout, DIFFERENT from both references and the other tiles: medium dark branching cracks, one sweeping diagonally across one half "
        "with two short offshoots, plus one short separate crack near a corner. Cracks clearly visible but not the boldest in the set. "
        "GREEN MOLD SPOTS CLEARLY VISIBLE BUT SPOTTY: irregular mottled dull moss-green spots, each several pixels wide with ragged borders, "
        "growing in the cracks at forks and along their length AND as small spots along one or two edges (e.g. bottom edge and one corner), "
        "roughly 2-4% of the surface total - clearly readable as green spots even when shrunk very small, but well under reference 2's dense coverage "
        "(reference 2 has mold smothering much of the tile; here most of the tile is clean grey stone, spots only, never merged into blankets or colonies). "
        "DOTS SUBORDINATE AND SPARSE: a few tiny grey pit/speckle dots in one or two small localized clusters only, not spread over the tile. "
        "NO chalk, no pale whitish patches anywhere on this tile."),
 "dots": ("dots-first", COMMON+" VARIANT 'dots first' - DOT/PITTING TEXTURE IS THE PRIORITY ELEMENT on this tile: "
        "invent a NEW moderate crack layout, DIFFERENT from both references and the other tiles: two medium branching cracks in separate halves joined by one short connecting crack. "
        "Cracks clearly dark and readable but subordinate to the dots. "
        "DOT TEXTURE CONCENTRATED AND LOCALIZED, NOT UNIFORM: dense clusters of tiny grey pits/speckles (slightly darker and slightly lighter grey only, not green) "
        "concentrated in 2-3 distinct areas only (e.g. a patch near the top-left, a patch near the bottom-right, a smaller patch mid-right), "
        "with completely CLEAN plain stone everywhere else - absolutely no uniform speckle spread over the whole tile (reference 1's dots were too uniform; do the opposite). "
        "MOLD SUBORDINATE AND TINY: only tiny green specks inside a few cracks (well under 1% of the surface), no mold patches, no edge mold. "
        "NO chalk, or at most a trace of pale weathering in one tiny spot - prefer none."),
 "chalk": ("chalk-first", COMMON+" VARIANT 'chalk first' - WHITE CHALKINESS IS THE PRIORITY ELEMENT on this tile: "
        "invent a NEW moderate crack layout, DIFFERENT from both references and the other tiles: medium dark branching cracks, one dominant bent zigzag crack "
        "plus two short side branches. Cracks clearly readable but subordinate to the chalk. "
        "CHALKY PATCHES PROMINENT BUT ODD AND LOCALIZED, NEVER BUSY: pale whitish-grey weathered chalky patches, visibly lighter and dusty/matte against the mid-grey stone, "
        "in one or two odd localized areas only (e.g. a chalky patch hugging one stretch of crack in one corner and a smaller chalky smudge near the opposite edge), "
        "roughly a few percent of the surface, ragged and irregular, never an all-over lightening, never white paint strokes, never busy or repeated everywhere; "
        "large areas of clean plain mid-grey stone remain. "
        "MOLD SUBORDINATE: small dull green spots nestled in the cracks (a few spots total, ~1-2% of surface), clearly green but small, no edge mold blankets. "
        "DOTS SUBORDINATE AND SPARSE: a few tiny grey pits/speckle dots in one small localized cluster only, clean stone elsewhere."),
}
CEILING=0.35
if len(sys.argv)<3:
    print("usage: gen.py <cracks|mold|dots|chalk> <attempt>  (attempt: 1 | retry1)"); sys.exit(2)
name=sys.argv[1]; attempt=sys.argv[2]
if name not in SAMPLES: print("bad sample"); sys.exit(2)
label,prompt=SAMPLES[name]
if attempt!="1":
    if name=="mold":
        prompt+=(" RETRY NOTE: the previous attempt's mold washed out to dull grey-green smudges that did not read as green at small size. "
                  "Make the mold spots UNMISTAKABLY GREEN: saturated dull moss/olive green (clearly green, like #5a7038 to #6d7f3f, noticeably greener than the grey stone), "
                  "each spot solid and readable at very small size, roughly 2-4% of the tile in discrete spots in the cracks and along one or two edges - still spots only, never blankets, never covering the tile.")
    elif name=="dots":
        prompt+=(" RETRY NOTE: the previous attempt's dots were too faint, too sparse and too evenly scattered - the dot element did not read at all. "
                  "Make the dot/pitting clusters BOLD and DENSE: tight clusters of clearly visible darker-and-lighter grey pits/dots concentrated in 2-3 distinct areas only, "
                  "dense enough to read instantly at very small tile size as a speckled patch, with completely clean plain stone everywhere else - absolutely no faint uniform scattering over the whole tile.")
    elif name=="cracks":
        prompt+=(" RETRY NOTE: make the tiny mold specks in a few cracks unmistakably green (saturated dull moss green) even though tiny, and keep dots only in a couple of localized clusters, not scattered uniformly.")
    elif name=="chalk":
        prompt+=(" RETRY NOTE: make the chalk patches clearly pale whitish and dusty against the stone, and the small mold spots in cracks unmistakably green.")
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor4-*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}", flush=True)
# at most 2 attempts per tile
prior_for_tile=[m for m in metas if f"-{name}-" in m or f"-{name}." in m]
# count successful/attempted metas for this tile (meta filenames: bfloor4-<name>[-retry1]-meta.json)
tile_metas=[m for m in metas if m.startswith(f"bfloor4-{name}")]
if len(tile_metas)>=2:
    print(f"STOP tile {name} already has {len(tile_metas)} attempts (max 2): {tile_metas}"); sys.exit(2)
if total+0.055>CEILING:
    print(f"STOP projected breach: prior=${total:.6f} + est 0.048 > ${CEILING} ceiling"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-bfloor4-{name}{suffix}.png"
meta_path=WORK/f"bfloor4-{name}{suffix}-meta.json"
if out.exists():
    print(f"STOP raw already exists {out} (use a new attempt suffix)"); sys.exit(2)
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"bfloor4-{name}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
print(f"CALL tile={name} ({label}) attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code
    err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"bfloor4-{name}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":name,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1)); sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":name,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":REFS_PATHS}
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
print(json.dumps({k:meta.get(k) for k in ("status","cost","usage","running_total_cost")},indent=1), flush=True)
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
