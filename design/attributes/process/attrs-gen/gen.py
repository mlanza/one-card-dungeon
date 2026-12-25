import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

STYLE = "16-bit pixel art game icon, single item centered on a fully transparent background, limited palette, dark outlines, two-tone shading, matching the reference sprites' rendering style, no text, no numbers, no letters, no other objects."
MODEL = "openai/gpt-image-2.6-sunburst"
ANCHOR = "design/monsters/successors/lizard-man-sprite.png"
OUTDIR = pathlib.Path("design/monsters/successors/attrs")
WORK = pathlib.Path("design/attributes/process/attrs-gen")

ICONS = {
 "health":  {"ref":"design/attributes/originals/health.png","size":"1024x1024","target":[35,34],
   "prompt":"a glossy red heart icon with a bright highlight, slightly plump and gamey. Fresh shape and plate shading, not a trace of the reference heart. " + STYLE},
 "range":   {"ref":"design/attributes/originals/bow.png","size":"1024x768","target":[50,36],
   "prompt":"a curved wooden toy recurve bow for a playful archery game icon, string drawn, side view, warm brown wood with wrapped grip, cartoon game prop, no arrows, no people. A fresh design, different limb curve and colour accents from the reference. " + STYLE},
 "defense": {"ref":"design/attributes/originals/shield.png","size":"1024x1024","target":[42,43],
   "prompt":"a sturdy round shield with metal rim and wood planks, diagonal iron bands, viewed straight on. Different banding and emblem than the reference (reference is plain round wood with rim — add bands and a central boss, keep round silhouette family). " + STYLE},
 "attack":  {"ref":"design/attributes/originals/sword.png","size":"1024x832","target":[47,39],
   "prompt":"a broadsword diagonally across the frame, steel blade with fuller line, gold crossguard, brown grip. Different sword proportions and guard shape from the reference. " + STYLE},
 "speed":   {"ref":"design/attributes/originals/boots.png","size":"1024x768","target":[53,40],
   "prompt":"a pair of sturdy leather boots side by side with folded cuffs and straps, warm brown. Fresh boot design with different cuff and strap details, not a copy. " + STYLE},
}

slug = sys.argv[1]
attempt = sys.argv[2] if len(sys.argv) > 2 else "1"
cfgc = ICONS[slug]
suffix = "" if attempt == "1" else f"-{attempt}"
out = OUTDIR / f"raw-{slug}{suffix}.png"
meta_path = WORK / f"{slug}-attempt{attempt}-meta.json"
if out.exists():
    print(f"SKIP existing {out}"); sys.exit(0)

key = os.environ["OPENROUTER_API_KEY"]
refs = []
for rp in [cfgc["ref"], ANCHOR]:
    b = base64.b64encode(pathlib.Path(rp).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
CFG = {"model":MODEL,"size":cfgc["size"],"quality":"medium","output_format":"png","background":"transparent","n":1}
payload = {"prompt":cfgc["prompt"],"input_references":refs,"response_format":"b64_json",**CFG}
(WORK / f"{slug}-attempt{attempt}-request.json").write_text(json.dumps({"prompt":cfgc["prompt"],"refs":[cfgc["ref"],ANCHOR],**CFG},indent=1))
req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
print(f"CALL {slug} attempt{attempt} {MODEL} {CFG['size']} refs={[cfgc['ref'],ANCHOR]}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body = r.read(); status = r.status; headers = dict(r.headers)
except urllib.error.HTTPError as e:
    body = e.read(); status = e.code; headers = {}
    err = body[:4000].decode(errors='replace')
    print(f"HTTP {status} {slug} {err}", flush=True)
    (WORK / f"{slug}-attempt{attempt}-error.json").write_text(err)
    meta_path.write_text(json.dumps({"slug":slug,"attempt":attempt,"status":status,"error":err,"cfg":CFG},indent=1))
    sys.exit(1)
except Exception as e:
    print(f"ERROR {slug} {type(e).__name__}: {e}", flush=True)
    meta_path.write_text(json.dumps({"slug":slug,"attempt":attempt,"error":f"{type(e).__name__}: {e}","cfg":CFG},indent=1))
    sys.exit(1)

data = json.loads(body)
usage = data.get("usage") or {}
meta = {"slug":slug,"attempt":attempt,"status":status,"model":MODEL,
        "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),
        "usage":usage,"cost":usage.get("cost"),"cfg":CFG,"prompt":cfgc["prompt"],
        "refs":[cfgc["ref"],ANCHOR],"target":cfgc["target"]}
print(json.dumps(meta,indent=1), flush=True)
if data.get("data"):
    item = data["data"][0]; raw = None
    if item.get("b64_json"): raw = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as ir: raw = ir.read()
    if raw:
        out.write_bytes(raw)
        im = Image.open(out); im.load()
        meta.update({"raw_size":list(im.size),"raw_mode":im.mode,"raw_bytes":len(raw),"raw_path":str(out)})
        if im.mode in ("RGBA","LA","PA"): meta["raw_alpha_extrema"] = list(im.getchannel("A").getextrema())
        meta_path.write_text(json.dumps(meta,indent=1))
        print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
    else:
        print(f"NO IMAGE BYTES {slug} keys={list(item.keys())}", flush=True); sys.exit(1)
else:
    print(f"NO DATA {slug} {json.dumps(data)[:2000]}", flush=True); sys.exit(1)
