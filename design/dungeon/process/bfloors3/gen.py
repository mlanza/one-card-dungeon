import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors3")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
REFS_PATHS=[
 "design/dungeon/successors/tiles3/bfloor2-sample2.png",
 "design/dungeon/successors/tiles3/bfloor-sample2.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain cracked stone floor tile only, single flat surface, freshly drawn at the same rough pixel scale as the references. "
 "COLOUR FAMILY: keep reference 1's mid-grey stone value exactly - cool medium grey, roughly #6a6e6d stone with a few lighter/darker grey facets. "
 "NOT charcoal, NOT black, NOT bluish-dark. Absolutely NO brown, tan, beige or sandy colours anywhere. "
 "OVERALL CHARACTER - SPARE AND CLEAN, comic-illustrator shorthand: suggest texture with marks only at points, like drawing some bricks on a house, not all the bricks. "
 "Most of the tile (at least two thirds) must be CLEAN, calm, plain mid-grey stone with NO marks at all. "
 "Every texture element is LOCALIZED in its own zone and the zones are separate from each other: "
 "pitted dot texture appears ONLY as one or two tight localized clusters/patches in a single area or two areas, never scattered over the whole tile; "
 "pale whitish chalky weathered patches appear only as one or two localized odd patches; "
 "green mold appears only as a few spotty patches/spots in cracks and/or along an edge, not everywhere. "
 "Large areas must stay completely clean and empty. Uneven, odd, hand-placed patching - do NOT distribute anything evenly or uniformly. "
 "CRACKS ARE PROMINENT: clearly dark branching crack lines that read instantly at very small tile size, never faint or hairline-thin, "
 "but cracks are the only element that may cross the tile; do not add filler texture elsewhere. "
 "MOLD MUST BE PRESENT AND CLEARLY GREEN at small size, but SPOTTY: a few discrete irregular mottled dull mossy-green patches/spots, each several pixels wide, "
 "with ragged borders, grown in the cracks and/or along edges as specified for this variant, "
 "roughly 2-4% of the surface in total. NOT a blanket, NOT colonies creeping everywhere, NOT pinhead specks, NOT faint tint, never neon, never a flat uniform green fill. "
 "Reference 2 shows an earlier mold idea: take only its habit of mold growing out of cracks and along edges, at much reduced spotty coverage. "
 "CHALKINESS MUST BE PRESENT: pale whitish-grey weathered chalky patches, visibly lighter than the stone, matte and dusty, localized as specified, "
 "not an all-over lightening, not white paint strokes. "
 "EVEN FLAT LIGHTING across the whole tile, uniform and shadowless: no cast shadows, no vignette, no beveled shading, no highlight modelling. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame.")
SAMPLES={
 "1": ("A-crack-mold", COMMON+" VARIANT A 'crack-mold': Invent a NEW crack layout, different from both references and the other variants: "
        "one dominant deep jagged main crack running diagonally from the top edge down to the bottom-right area, with two or three short branching offshoots, "
        "plus one short separate crack in a corner. "
        "GREEN MOLD SPOTS CONCENTRATED IN THE MAIN CRACKS: clusters of dull moss-green mold growing inside and spilling just out of the main crack at its forks and along its length, "
        "a few spots also in the short corner crack. Mold lives in the cracks, nowhere else on the clean stone. "
        "ONE DOT-CLUSTER ZONE ONLY: a single localized patch of grey pitting/dots in one area away from the mold (e.g. upper-left quadrant area); "
        "everywhere else completely clean - absolutely NO dots scattered across the whole tile. "
        "ONE CHALKY PATCH: a single pale whitish weathered patch in a separate area from both (e.g. lower-left), visibly chalky and dusty. "
        "Keep the rest of the tile clean plain mid-grey stone."),
 "2": ("B-edge-mold", COMMON+" VARIANT B 'edge-mold': Invent a NEW crack layout, different from both references and the other variants: "
        "a loose angular polygonal crack network meeting near the centre with rough joints, short branches toward the corners, "
        "one crack reaching a crack junction near an edge. "
        "GREEN MOLD ALONG EDGES AND CRACK JUNCTIONS: a few irregular moss-green mold patches hugging ONE or TWO edges only (e.g. bottom edge and a corner of the right edge) "
        "plus small mold spots at one or two crack junctions near those edges. Ragged, blotchy, spotty - never a continuous sheet along the edge, never mold in the centre of the stone. "
        "TWO SEPARATE DOT-CLUSTER ZONES: small localized clusters of grey pits/dots in exactly two separate areas (e.g. one near the top, one near the left), "
        "and NO dots anywhere else - the middle and most edges stay completely clean. "
        "CHALKINESS FOLLOWING A CRACK: pale whitish chalky weathering hugging one stretch of a single crack, like dusty pale erosion along that crack only, "
        "in a zone separate from the mold edges. "
        "Keep most of the tile clean plain mid-grey stone."),
 "3": ("C-balanced-amalgam", COMMON+" VARIANT C 'balanced amalgam': Invent a NEW crack layout, different from both references and the other variants: "
        "two medium branching cracks, one in the upper half and one in the lower half, linked by a single prominent connecting crack, forming one loose connected crack path across the tile. "
        "EACH ELEMENT IN ITS OWN ZONE: (1) a GREEN MOLD patch cluster in the bottom corner area, grown in the crack there and along the bottom/corner edge, spotty and ragged; "
        "(2) ONE DOT CLUSTER mid-tile: a single localized patch of grey pitting/dots near the centre, away from the mold; "
        "(3) ONE CHALKY PATCH in the OPPOSITE corner from the mold: pale whitish weathered patch in the top corner area, following the crack there; "
        "(4) the connecting cracks link these zones. "
        "No element repeats elsewhere: no mold at the chalk corner, no dots near the mold, no chalk in the middle. "
        "Keep the large areas between zones clean plain mid-grey stone."),
}
if len(sys.argv)<3:
    print("usage: gen.py <1|2|3> <1|retry1>"); sys.exit(2)
sample=sys.argv[1]; attempt=sys.argv[2]
if sample not in SAMPLES: print("bad sample"); sys.exit(2)
label,prompt=SAMPLES[sample]
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor3-sample*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}", flush=True)
if total>=0.25:
    print("STOP budget ceiling $0.25"); sys.exit(2)
if total+0.055>0.25:
    print(f"STOP projected breach: prior=${total:.6f} + est > $0.25 ceiling"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-bfloor3-sample{sample}{suffix}.png"
meta_path=WORK/f"bfloor3-sample{sample}{suffix}-meta.json"
if out.exists():
    print(f"STOP raw already exists {out} (use a new attempt suffix)"); sys.exit(2)
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"bfloor3-sample{sample}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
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
    (WORK/f"bfloor3-sample{sample}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1)); sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":REFS_PATHS}
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
print(json.dumps({k:meta[k] for k in ("status","cost","usage","running_total_cost")},indent=1), flush=True)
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
