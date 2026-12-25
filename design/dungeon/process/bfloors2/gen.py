import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles3")
WORK=pathlib.Path("design/dungeon/process/bfloors2")
OUTDIR.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
# Anchor references IN ORDER: 1 = chosen Sample 2 family (grey value/texture only),
# 2 = original plain-b (crack prominence/structure only, NOT its brown palette)
REFS_PATHS=[
 "design/dungeon/successors/tiles3/bfloor-sample2.png",
 "design/dungeon/originals/plain-b.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain cracked stone floor tile only, single flat surface, freshly drawn at the same rough pixel scale as the references. "
 "COLOUR FAMILY: follow reference 1 ONLY for its mid-grey weathered stone value and texture (cool medium grey, roughly #6a6e6d stone "
 "with lighter and darker grey facets). Do NOT darken toward charcoal or black. "
 "Absolutely NO brown, tan, beige or sandy colours anywhere (ignore reference 2's brown palette entirely; take only its crack prominence from it). "
 "CRACKS ARE PROMINENT AND HIGH-CONTRAST: thick-enough, clearly dark, branching crack lines that read instantly at very small tile size, "
 "like the bold cracks of the original plain tiles - never faint, never hairline-thin, never swallowed by texture. "
 "SMATTERING OF DOTS as pure surface texture: many tiny grey speckles, pits and dots scattered across the whole stone in slightly darker and "
 "slightly lighter GREY (not green, not mold) - a visible pitted/speckled stone surface, evenly distributed. "
 "MOLD RULE FOR ALL THREE SAMPLES: mold appears ONLY as small discrete SPOTS - tiny clustered dots and small specks growing out of cracks "
 "(and where specified, edges) - NOT as large blotchy patches, NOT as spreading blankets or colonies, NOT creeping sheets. "
 "Most of the tile is plain mid-grey stone; mold spots are a sparse texture accent. Mold colour dull mossy/sage green, mottled, never neon, never a uniform flat fill. "
 "EVEN FLAT LIGHTING across the whole tile, uniform and shadowless: no cast shadows, no vignette, no beveled shading, no highlight modelling. "
 "No inset raised block, no stairs steps, no numbers, no text, no symbols, no objects, no monsters, no walls, no border frame.")
SAMPLES={
 "1": ("A-light-spots", COMMON+" VARIANT A (light spots): Invent a NEW crack layout, DIFFERENT from reference 1's crack pattern and from any other tile: "
        "two long branching cracks crossing diagonally, one running from the top-left area down toward the centre where it forks into a Y, "
        "the other sweeping across the lower third, joined by one short offshoot. "
        "MOLD IS VERY SPARSE AND LIGHT BUT CLEARLY VISIBLE AT SMALL TILE SIZE: only a few small green spots sitting INSIDE the crack lines themselves, "
        "each spot a cluster several pixels wide (roughly 3-6 pixels across at tile scale) in dull mossy green, nestled at crack forks and along the cracks - "
        "about five to eight such spots in total, covering well under 2% of the surface, but every spot must read instantly as a green spot when the tile is shrunk very small; do NOT make them pinhead specks or faint tints. "
        "NO mold spots along any tile edge at all - edges are clean grey stone. "
        "No mold patches anywhere else on the surface. "
        "RETRY NOTE: a previous attempt made the mold nearly invisible; the green spots in the cracks must be unmistakable, while still remaining only small spots. "
        "DOT TEXTURE MODERATE: a clearly visible but moderate smattering of small grey pit/speckle dots across the stone."),
 "2": ("B-crack-edge-spots", COMMON+" VARIANT B (crack + edge spots): Invent a NEW crack layout, DIFFERENT from reference 1's crack pattern and from the other variants: "
        "a loose polygonal crack network - several cracks meeting near the centre forming rough angular joints, with short branches reaching toward the corners. "
        "MOLD AS SMALL SPOTS IN TWO PLACES: (1) small discrete green spot-clusters inside the crack lines, and (2) sparse small green spots along "
        "ONE OR TWO edges only (e.g. a few spots hugging the top edge and a few along the left edge), each spot just a few pixels wide. "
        "Total mold coverage about 2-3% of the surface: still only small spots, NEVER large patches, never a sheet along the edge. "
        "DOT TEXTURE MORE VISIBLE: a stronger, more obvious smattering of small grey pit/speckle dots across the whole stone than a lightly textured tile."),
 "3": ("C-patchy-spots", COMMON+" VARIANT C (patchy spots): Invent a NEW crack layout, DIFFERENT from reference 1's crack pattern and from the other variants: "
        "one dominant jagged main crack running from near the top edge down to near the bottom edge in a bent zigzag, plus two short side-branch cracks "
        "striking off it in the upper and lower halves. "
        "MOLD AS A FEW SLIGHTLY LARGER SPOTS: a small number (about five to eight) of slightly larger discrete green mold spots - bigger specks/clusters, "
        "still clearly individual SPOTS with ragged dotted borders, clustered right at the cracks and near one or two edges. "
        "Total mold coverage roughly 3-5% of the surface - noticeably present but still spots, LESS coverage than a blotchy patch tile, never merged into patches or blankets. "
        "HEAVIEST DOT TEXTURE OF THE THREE: a dense, clearly visible smattering of tiny grey pit/speckle dots all across the stone surface."),
}
if len(sys.argv)<3:
    print("usage: gen.py <1|2|3> <attempt>  (attempt: 1 | retry1)"); sys.exit(2)
sample=sys.argv[1]; attempt=sys.argv[2]
if sample not in SAMPLES: print("bad sample"); sys.exit(2)
label,prompt=SAMPLES[sample]
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0; metas=[]
for mp in sorted(WORK.glob("bfloor2-sample*-meta.json")):
    try:
        d=json.loads(mp.read_text()); metas.append(mp.name)
        c=d.get("cost") or (d.get("usage") or {}).get("cost") or 0
        total+=c
    except Exception: pass
print(f"prior total=${total:.6f} metas={metas}")
if total>=0.25:
    print("STOP budget ceiling $0.25"); sys.exit(2)
if total+0.055>0.25:
    print(f"STOP projected breach: prior=${total:.6f} + est 0.045 > $0.25 ceiling"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/f"raw-bfloor2-sample{sample}{suffix}.png"
meta_path=WORK/f"bfloor2-sample{sample}{suffix}-meta.json"
if out.exists():
    print(f"STOP raw already exists {out} (use a new attempt suffix to regenerate)"); sys.exit(2)
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"bfloor2-sample{sample}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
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
    (WORK/f"bfloor2-sample{sample}{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1))
    sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"sample":sample,"label":label,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":prompt,"refs":REFS_PATHS}
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
print(json.dumps(meta,indent=1), flush=True)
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
