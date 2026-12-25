import os, json, base64, urllib.request, urllib.error, pathlib
from PIL import Image
STYLE="16-bit pixel art, top-down game tile, limited palette, dark outlines, two-tone shading, matching the reference tile's rendering style, no numbers, no text, no symbols, no characters."
MODEL="openai/gpt-image-2.6-sunburst"
prompt=("a spiral staircase seen from above, stone steps winding down around a central newel post, greyish stone steps in similar grey tones to the reference stairs, on a fully transparent background (the staircase is a separate overlay piece that sits on top of a floor tile). "
"Clarification: successive trapezoidal stone treads should follow a winding spiral path and overlap each other as they descend around the post, so it reads as a staircase climbing around a centre — NOT radial fan blades, NOT pie slices / window spokes. "+STYLE)
key=os.environ["OPENROUTER_API_KEY"]
refs=[]
for rp in ["design/dungeon/originals/stairs.png","design/dungeon/successors/tiles/plain-a.png"]:
    b=base64.b64encode(pathlib.Path(rp).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"transparent","n":1}
payload={"prompt":prompt,"input_references":refs,"response_format":"b64_json",**CFG}
pathlib.Path("design/dungeon/process/tiles2-gen/spiral-stairs-retry-request.json").write_text(json.dumps({"prompt":prompt,"refs":["design/dungeon/originals/stairs.png","design/dungeon/successors/tiles/plain-a.png"],**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(), headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
print("CALL spiral-stairs retry", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r: body=r.read(); status=r.status
except urllib.error.HTTPError as e:
    err=e.read()[:4000].decode(errors='replace'); print(f"HTTP {e.code} {err}", flush=True)
    pathlib.Path("design/dungeon/process/tiles2-gen/spiral-stairs-retry-error.json").write_text(err); raise SystemExit(1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"slug":"spiral-stairs","attempt":2,"status":status,"model":MODEL,"usage":usage,"cost":cost,"cfg":CFG,"prompt":prompt,"refs":["design/dungeon/originals/stairs.png","design/dungeon/successors/tiles/plain-a.png"],"reason_retry":"attempt1 read as radial fan/pie wedges, not winding descending treads"}
print(json.dumps(meta,indent=1), flush=True)
item=data["data"][0]; raw=base64.b64decode(item["b64_json"]) if item.get("b64_json") else urllib.request.urlopen(item["url"]).read()
out=pathlib.Path("design/dungeon/process/tiles2-gen/raw-spiral-stairs-retry.png"); out.write_bytes(raw)
im=Image.open(out); im.load(); meta.update({"raw_size":list(im.size),"raw_mode":im.mode,"raw_bytes":len(raw),"raw_path":str(out)})
if im.mode=="RGBA": meta["raw_alpha_extrema"]=list(im.getchannel("A").getextrema())
pathlib.Path("design/dungeon/process/tiles2-gen/spiral-stairs-retry-meta.json").write_text(json.dumps(meta,indent=1))
print(f"saved {out} {im.size} {im.mode} {len(raw)}B cost={cost}")
