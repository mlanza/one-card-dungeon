"""Slate competition entry: 2 Sunburst generations (floor-1 broad slab, floor-2 two staggered flags).
Refs anchor pixel scale / crack / joint style; colours are directed in prompt (palette enforced in post.py).
"""
import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
OUTDIR = pathlib.Path("design/dungeon/competition/slate")

SHARED = (
    "16-bit retro pixel art, top-down view of a DARK SLATE dungeon floor slab, filling the entire square frame edge to edge, "
    "slightly rounded corners. One thick stone slab with a strong bevel: pale cool highlight along the top and left inner edges, "
    "deep dark shading along the bottom and right inner edges, multiple blue-grey tones, fine pitting and speckle texture. "
    "Colour direction (overrides the warm browns of the references): cold blue-grey slate body, near-black green-brown joints and cracks, "
    "small damp moss tufts growing only in cracks and along joints (muted dark green, a few brighter green pixels). "
    "Match the reference tiles' chunky pixel scale, crack drawing and shading style — it must look like it belongs in the same tileset, freshly drawn. "
    "Absolutely no numbers, no letters, no symbols, no characters, no monsters, no objects, no scenery. Floor only."
)

VARIANTS = {
    "floor-1": {
        "desc": "ONE single broad slate slab covering the whole tile, crossed by one thin diagonal crack running from upper-right to lower-left with small moss tufts in the crack and faint pitting speckle across the surface.",
        "refs": ["design/dungeon/successors/tiles/plain-b.png", "design/dungeon/originals/stone-block.png"],
    },
    "floor-2": {
        "desc": "TWO staggered rectangular slate flags side by side filling the whole tile, separated by one stepped near-black green-brown joint running vertically with a jog in the middle, both flags separately beveled (pale top/left edges, dark bottom/right edges), moss tufts clustered along the joint, and the thin crack path different from any single-slab tile: a short crack branching in the right flag only.",
        "refs": ["design/dungeon/successors/tiles/brick-wall-v4.png", "design/dungeon/successors/tiles/plain-b.png"],
    },
}

key = os.environ["OPENROUTER_API_KEY"]
only = sys.argv[1] if len(sys.argv) > 1 else None
total = 0.0; results = []
for variant, spec in VARIANTS.items():
    if only and variant != only: continue
    out = OUTDIR / f"raw-{variant}.png"
    meta_path = OUTDIR / f"{variant}-meta.json"
    if out.exists() and meta_path.exists():
        m = json.loads(meta_path.read_text()); c = (m.get("usage") or {}).get("cost", 0)
        print(f"SKIP existing {variant} cost={c}"); total += c or 0; results.append(m); continue
    prompt = SHARED.replace("DARK SLATE dungeon floor slab", f"DARK SLATE dungeon floor slab: {spec['desc']}")
    refs = []
    for rp in spec["refs"]:
        b = base64.b64encode(pathlib.Path(rp).read_bytes()).decode()
        refs.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b}"}})
    payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
    (OUTDIR / f"{variant}-request.json").write_text(json.dumps({"prompt": prompt, "refs": spec["refs"], **CFG}, indent=1))
    req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    print(f"CALL {variant} {MODEL} refs={spec['refs']}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read(); status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); status = e.code
        err = body[:4000].decode(errors='replace')
        print(f"HTTP {status} {variant} {err}", flush=True)
        (OUTDIR / f"{variant}-error.json").write_text(err)
        results.append({"variant": variant, "error": err, "status": status}); continue
    data = json.loads(body); usage = data.get("usage") or {}; cost = usage.get("cost")
    meta = {"variant": variant, "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": spec["refs"]}
    if cost: total += cost
    if data.get("data"):
        item = data["data"][0]; raw = None
        if item.get("b64_json"): raw = base64.b64decode(item["b64_json"])
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as ir: raw = ir.read()
        if raw:
            out.write_bytes(raw)
            im = Image.open(out); im.load()
            meta["raw_size"] = list(im.size); meta["raw_mode"] = im.mode; meta["raw_bytes"] = len(raw); meta["raw_path"] = str(out)
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else: print(f"NO IMAGE BYTES {variant} keys={list(item.keys())}", flush=True)
    else: print(f"NO DATA {variant} {json.dumps(data)[:2000]}", flush=True)
    meta_path.write_text(json.dumps(meta, indent=1)); results.append(meta)
    print(f"cost=${cost} RUNNING TOTAL=${total:.6f}", flush=True)
(OUTDIR / "gen-summary.json").write_text(json.dumps({"total_cost": total, "results": results}, indent=1))
print(f"TOTAL cost=${total:.6f}")
