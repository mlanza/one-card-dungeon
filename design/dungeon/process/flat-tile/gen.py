import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
WORK=pathlib.Path("design/dungeon/process/flat-tile")
REFS_PATHS=[
 "design/dungeon/successors/tiles/plain-a.png",
 "design/dungeon/originals/plain-a.png",
]
PROMPT=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge: "
 "plain cracked tan stone, light sandy brown with dark crack lines only. "
 "EVEN FLAT LIGHTING across the whole tile, uniform and shadowless: absolutely no cast shadows, no dotted shadow bands, "
 "no darkened edges, no vignette, no gradient shading at any edge, no beveled shading, no highlight/shadow modelling. "
 "The first reference has a dotted shading band along its bottom edge - do NOT reproduce that band or any shading; take only its palette, crack style and pixel scale. "
 "Match the reference tiles' palette, crack style and pixel scale exactly, freshly drawn. "
 "No numbers, no text, no symbols, no objects, no monsters, no stairs.")
KEY=os.environ["OPENROUTER_API_KEY"]
attempt=sys.argv[1] if len(sys.argv)>1 else "1"  # 1 or retry1
# budget accounting from meta files
total=0.0
for mp in sorted(WORK.glob("plain-a-flat*-meta.json")):
    try: total+= (json.loads(mp.read_text()).get("usage") or {}).get("cost") or 0
    except Exception: pass
print(f"prior total=${total:.6f}")
if total>=0.50:
    print("STOP budget ceiling"); sys.exit(2)
suffix="" if attempt=="1" else f"-{attempt}"
out=OUTDIR/"raw-plain-a-flat.png"
meta_path=WORK/f"plain-a-flat{suffix}-meta.json"
if attempt!="1" and out.exists():
    # retry writes distinct path then caller may promote? Task says raw path fixed; keep retry distinct to preserve attempt1 for inspection, caller decides.
    out=OUTDIR/f"raw-plain-a-flat{suffix}.png"
refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":PROMPT,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"plain-a-flat{suffix}-request.json").write_text(json.dumps({"prompt":PROMPT,"refs":REFS_PATHS,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
print(f"CALL attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code
    err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"plain-a-flat{suffix}-error.json").write_text(err)
    meta={"attempt":attempt,"status":status,"error":err[:1000],"cost":None,"usage":None}
    meta_path.write_text(json.dumps(meta,indent=1))
    sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"attempt":attempt,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":PROMPT,"refs":REFS_PATHS}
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
