import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

STYLE = "16-bit pixel art, top-down game tile, limited palette, dark outlines, two-tone shading, matching the reference tile's rendering style, no numbers, no text, no symbols, no characters."
MODEL="openai/gpt-image-2.6-sunburst"
COHESION="design/dungeon/successors/tiles/plain-a.png"
CONCEPTS={
 "cobblestone": {
   "desc":"a floor tile made of individual grey cobblestones, rounded stones with dark gaps between them, greyish tones, filling the square frame edge to edge",
   "ref":"design/dungeon/originals/plain-a.png",
   "background":"opaque",
 },
 "spiral-stairs": {
   "desc":"a spiral staircase seen from above, stone steps winding down around a central newel post, greyish stone steps in similar grey tones to the reference stairs, on a fully transparent background (the staircase is a separate overlay piece that sits on top of a floor tile)",
   "ref":"design/dungeon/originals/stairs.png",
   "background":"transparent",
 },
 "boulder-wall": {
   "desc":"a wall made of one squarish boulder block, grey stone with a few dark cracks running across it, slightly rounded edges/corners, filling the square frame edge to edge",
   "ref":"design/dungeon/originals/brick-wall.png",
   "background":"opaque",
 },
}
OUTDIR=pathlib.Path("design/monsters/successors/tiles2")
WORK=pathlib.Path("design/dungeon/process/tiles2-gen")
key=os.environ["OPENROUTER_API_KEY"]
total=0.0
results=[]
only=sys.argv[1] if len(sys.argv)>1 else None
for slug,cfgc in CONCEPTS.items():
    if only and slug!=only: continue
    ref_path=cfgc["ref"]
    out=OUTDIR/f"raw-{slug}.png"
    meta_path=WORK/f"{slug}-meta.json"
    if out.exists() and meta_path.exists():
        m=json.loads(meta_path.read_text()); c=(m.get("usage") or {}).get("cost",0)
        print(f"SKIP existing {slug} cost={c}"); total+=c or 0; results.append(m); continue
    prompt=f"{cfgc['desc']}. {STYLE}"
    # NOTE distinctness
    if slug=="cobblestone":
        prompt+=" Distinct pattern: individual rounded cobblestones, not a copy of the reference's cracked flat stone."
    if slug=="boulder-wall":
        prompt+=" One boulder block only, NOT brick courses or staggered bricks."
    CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":cfgc["background"],"n":1}
    refs=[]
    for rp in [ref_path, COHESION]:
        b=base64.b64encode(pathlib.Path(rp).read_bytes()).decode()
        refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
    payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
    (WORK/f"{slug}-request.json").write_text(json.dumps({"prompt":prompt,"refs":[ref_path,COHESION],**CFG},indent=1))
    req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
    print(f"CALL {slug} {MODEL} {CFG['size']} bg={CFG['background']} refs={[ref_path,COHESION]}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body=r.read(); status=r.status
    except urllib.error.HTTPError as e:
        body=e.read(); status=e.code
        err=body[:4000].decode(errors='replace')
        print(f"HTTP {status} {slug} {err}", flush=True)
        (WORK/f"{slug}-error.json").write_text(err)
        results.append({"slug":slug,"error":err,"status":status}); continue
    except Exception as e:
        print(f"ERROR {slug} {type(e).__name__}: {e}", flush=True)
        results.append({"slug":slug,"error":f"{type(e).__name__}: {e}"}); continue
    data=json.loads(body)
    usage=data.get("usage") or {}
    cost=usage.get("cost")
    meta={"slug":slug,"status":status,"model":MODEL,"usage":usage,"cost":cost,"cfg":CFG,"prompt":prompt,"refs":[ref_path,COHESION]}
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
            if im.mode in ("RGBA","LA"):
                meta["raw_alpha_extrema"]=list(im.getchannel("A").getextrema())
            meta_path.write_text(json.dumps(meta,indent=1))
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else:
            print(f"NO IMAGE BYTES {slug} keys={list(item.keys())}", flush=True)
    else:
        print(f"NO DATA {slug} {json.dumps(data)[:2000]}", flush=True)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
    (WORK/"gen-summary.json").write_text(json.dumps({"total_cost":total,"results":results},indent=1))
print(f"TOTAL cost=${total:.6f}")
