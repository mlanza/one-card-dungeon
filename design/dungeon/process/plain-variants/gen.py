import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
WORK=pathlib.Path("design/dungeon/process/plain-variants")
REFS_PATHS=[
 "design/dungeon/originals/plain-a.png",
 "design/dungeon/successors/tiles/plain-a.png",
 "design/dungeon/originals/stone-block.png",
]
COMMON=("16-bit pixel art dungeon floor tile, top-down view, filling the entire square frame edge to edge, "
 "plain cracked tan stone, light sandy brown with dark crack lines and subtle edge wear, "
 "matching the reference tiles' palette, pixel scale, outline treatment and shading exactly — same tileset, freshly drawn. "
 "Absolutely no numbers, no text, no symbols, no objects, no monsters, no stairs.")
VARIANTS={
 "v2": COMMON+" Crack pattern: cracks branching from the top-left corner and one long crack across the middle.",
 "v3": COMMON+" Crack pattern: cracks concentrated along the right edge with one chip in the bottom-left corner.",
}
KEY=os.environ["OPENROUTER_API_KEY"]
total=0.0
# account prior attempts in this run if meta exists
for v in VARIANTS:
    for suffix in ["", "-retry1"]:
        mp=WORK/f"plain-a-{v}{suffix}-meta.json"
        if mp.exists():
            try:
                c=(json.loads(mp.read_text()).get("usage") or {}).get("cost") or 0
                total+=c; print(f"prior {v}{suffix} cost={c} total={total}")
            except Exception: pass

only=sys.argv[1] if len(sys.argv)>1 else None
force = len(sys.argv)>2 and sys.argv[2]=="retry1"
for v,prompt in VARIANTS.items():
    if only and v!=only: continue
    suffix="-retry1" if force else ""
    out=OUTDIR/f"raw-plain-a-{v}{suffix}.png" if force else OUTDIR/f"raw-plain-a-{v}.png"
    # retry replaces canonical raw after inspection in separate step; here retry writes distinct then caller copies if good
    meta_path=WORK/f"plain-a-{v}{suffix}-meta.json"
    if out.exists() and meta_path.exists() and not force:
        m=json.loads(meta_path.read_text()); print(f"SKIP existing {v} cost={(m.get('usage') or {}).get('cost')}"); continue
    if total>=0.50:
        print(f"STOP budget ceiling reached total=${total:.6f}"); break
    refs=[]
    for p in REFS_PATHS:
        b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
        refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
    payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
    (WORK/f"plain-a-{v}{suffix}-request.json").write_text(json.dumps({"prompt":prompt,"refs":REFS_PATHS,**CFG},indent=1))
    req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"}, method="POST")
    print(f"CALL {v}{suffix} {MODEL} refs={REFS_PATHS}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body=r.read(); status=r.status; headers=dict(r.headers)
    except urllib.error.HTTPError as e:
        body=e.read(); status=e.code
        err=body[:4000].decode(errors='replace')
        print(f"HTTP {status} {v}{suffix} {err}", flush=True)
        (WORK/f"plain-a-{v}{suffix}-error.json").write_text(err)
        if status==403:
            print("STOP 403 budget/permission — reporting"); break
        continue
    data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
    meta={"variant":v,"retry":force,"status":status,"model":MODEL,"usage":usage,"cost":cost,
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
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else: print(f"NO IMAGE BYTES {v} keys={list(item.keys())}", flush=True)
    else: print(f"NO DATA {v} {json.dumps(data)[:2000]}", flush=True)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
print(f"TOTAL cost=${total:.6f}")
