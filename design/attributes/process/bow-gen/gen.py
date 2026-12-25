import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

MODEL = "openai/gpt-image-2.6-sunburst"
OUTDIR = pathlib.Path("design/monsters/successors/attrs")
WORK = pathlib.Path("design/attributes/process/bow-gen")
REFS = [
    "design/attributes/originals/bow.png",
    "design/attributes/successors/range.png",
    "design/monsters/successors/lizard-man-sprite.png",
]
PROMPT = (
    "16-bit pixel art game icon of a single wooden bow at rest, NOT drawn: "
    "tilted diagonally about 45 degrees with the top tip at the upper-left and the bottom tip at the lower-right, "
    "limbs curving away toward the upper-right, string a straight slack line connecting the two tips "
    "(no V pull, no arrow, no hand, no archer), warm brown wood with a wrapped grip and pale horn tips, "
    "single item centered on a fully transparent background, limited palette, dark outlines, two-tone shading, "
    "matching the reference sprites' style, no text, no numbers, no other objects. "
    "IMPORTANT pose correction: the second reference image shows a rejected bow that is vertical and pulled/drawn in a V shape — "
    "do NOT copy its pose or orientation; use it only for colour palette cohesion. "
    "The FIRST reference shows the correct orientation and undrawn rest pose to match in angle (diagonal, upper tip top-left, "
    "lower tip bottom-right, limb bulging toward top-right, straight diagonal string), but draw a FRESH bow design, not a trace or clone of it."
)
CFG = {"model": MODEL, "size": "1024x768", "quality": "medium", "output_format": "png", "background": "transparent", "n": 1}

attempt = sys.argv[1] if len(sys.argv) > 1 else "1"
suffix = "" if attempt == "1" else f"-{attempt}"
out = OUTDIR / f"raw-range-v2{suffix}.png"
meta_path = WORK / f"attempt{attempt}-meta.json"
if out.exists():
    print(f"SKIP existing {out}"); sys.exit(0)

key = os.environ["OPENROUTER_API_KEY"]
refs = []
for rp in REFS:
    b = base64.b64encode(pathlib.Path(rp).read_bytes()).decode()
    refs.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b}"}})
payload = {"prompt": PROMPT, "input_references": refs, "response_format": "b64_json", **CFG}
(WORK / f"attempt{attempt}-request.json").write_text(json.dumps({"prompt": PROMPT, "refs": REFS, **CFG}, indent=1))
req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
print(f"CALL range-v2 attempt{attempt} {MODEL} refs={REFS}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body = r.read(); status = r.status; headers = dict(r.headers)
except urllib.error.HTTPError as e:
    body = e.read(); status = e.code; headers = {}
    err = body[:4000].decode(errors="replace")
    print(f"HTTP {status} range-v2 {err}", flush=True)
    meta_path.write_text(json.dumps({"attempt": attempt, "status": status, "error": err, "cfg": CFG}, indent=1))
    sys.exit(1)
except Exception as e:
    print(f"ERROR range-v2 {type(e).__name__}: {e}", flush=True)
    meta_path.write_text(json.dumps({"attempt": attempt, "error": f"{type(e).__name__}: {e}", "cfg": CFG}, indent=1))
    sys.exit(1)

data = json.loads(body)
usage = data.get("usage") or {}
meta = {"attempt": attempt, "status": status, "model": MODEL,
        "provider": headers.get("X-Provider-Name") or headers.get("x-provider-name"),
        "generation_id": headers.get("X-Generation-Id") or headers.get("x-generation-id"),
        "usage": usage, "cost": usage.get("cost"), "cfg": CFG, "prompt": PROMPT, "refs": REFS}
print(json.dumps(meta, indent=1), flush=True)
if data.get("data"):
    item = data["data"][0]; raw = None
    if item.get("b64_json"): raw = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as ir: raw = ir.read()
    if raw:
        out.write_bytes(raw)
        im = Image.open(out); im.load()
        meta.update({"raw_size": list(im.size), "raw_mode": im.mode, "raw_bytes": len(raw), "raw_path": str(out)})
        if im.mode in ("RGBA", "LA", "PA"): meta["raw_alpha_extrema"] = list(im.getchannel("A").getextrema())
        meta_path.write_text(json.dumps(meta, indent=1))
        print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
    else:
        print(f"NO IMAGE BYTES range-v2 keys={list(item.keys())}", flush=True); sys.exit(1)
else:
    print(f"NO DATA range-v2 {json.dumps(data)[:2000]}", flush=True); sys.exit(1)
