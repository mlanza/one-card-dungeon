import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

VARIANTS = {
 "plain-a": "plain cracked tan stone tile, light sandy brown with dark crack lines",
 "stone-block": "tan cracked stone tile with one large grey stone block inset in the centre, beveled edges",
 "stairs": "stone stair tile descending, steps visible from above in the corner style of the reference",
 "plain-b": "plain cracked dark brown earth tile, darker and richer brown with dark cracks",
 "brick-wall": "grey brick wall filling the tile, staggered brick courses with dark mortar and tiny moss hints",
}
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
WORK=pathlib.Path("design/dungeon/process/tiles-gen")
key=os.environ["OPENROUTER_API_KEY"]
total=0.0
results=[]
only=sys.argv[1] if len(sys.argv)>1 else None
for variant,desc in VARIANTS.items():
    if only and variant!=only: continue
    ref_path=f"design/dungeon/originals/{variant}.png"
    out=OUTDIR/f"raw-{variant}.png"
    meta_path=WORK/f"{variant}-meta.json"
    if out.exists() and meta_path.exists():
        m=json.loads(meta_path.read_text()); c=(m.get("usage") or {}).get("cost",0)
        print(f"SKIP existing {variant} cost={c}"); total+=c or 0; results.append(m); continue
    prompt=(f"16-bit pixel art dungeon tile, top-down view, filling the entire square frame edge to edge with no border and no background visible around it: {desc}. "
            "Match the reference tile's palette, pixel scale, outline and crack/shading style exactly — it must look like it belongs in the same tileset, freshly drawn. "
            "Absolutely no numbers, no letters, no symbols, no characters, no monsters, no objects on the tile.")
    b=base64.b64encode(pathlib.Path(ref_path).read_bytes()).decode()
    refs=[{"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}}]
    payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
    (WORK/f"{variant}-request.json").write_text(json.dumps({"prompt":prompt,"refs":[ref_path],**CFG},indent=1))
    req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
    print(f"CALL {variant} {CFG['model']} {CFG['size']} ref={ref_path}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body=r.read(); status=r.status; headers=dict(r.headers)
    except urllib.error.HTTPError as e:
        body=e.read(); status=e.code
        err=body[:4000].decode(errors='replace')
        print(f"HTTP {status} {variant} {err}", flush=True)
        (WORK/f"{variant}-error.json").write_text(err)
        results.append({"variant":variant,"error":err,"status":status}); continue
    data=json.loads(body)
    usage=data.get("usage") or {}
    cost=usage.get("cost")
    meta={"variant":variant,"status":status,"model":MODEL,"usage":usage,"cost":cost,"cfg":CFG,"prompt":prompt,"ref":ref_path}
    print(json.dumps(meta,indent=1), flush=True)
    meta_path.write_text(json.dumps(meta,indent=1))
    if cost: total+=cost
    if data.get("data"):
        item=data["data"][0]; raw=None
        if item.get("b64_json"): raw=base64.b64decode(item["b64_json"])
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as ir: raw=ir.read()
        if raw:
            out.write_bytes(raw)
            im=Image.open(out); im.load()
            meta["raw_size"]=list(im.size); meta["raw_mode"]=im.mode; meta["raw_bytes"]=len(raw); meta["raw_path"]=str(out)
            meta_path.write_text(json.dumps(meta,indent=1))
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else:
            print(f"NO IMAGE BYTES {variant} keys={list(item.keys())}", flush=True)
    else:
        print(f"NO DATA {variant} {json.dumps(data)[:2000]}", flush=True)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
(WORK/"gen-summary.json").write_text(json.dumps({"total_cost":total,"results":results},indent=1))
print(f"TOTAL cost=${total:.6f}")
