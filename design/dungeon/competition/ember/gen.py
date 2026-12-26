import os, json, base64, urllib.request, urllib.error, pathlib
from PIL import Image

# Ember competition entry: two Sunburst calls max, $0.12 ceiling.
# Run from project root: PYTHONPATH=/tmp/ocd-pylibs python3 design/dungeon/competition/ember/gen.py [floor-1|floor-2]
MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
OUTDIR = pathlib.Path("design/dungeon/competition/ember")
REFS = [
    "design/dungeon/originals/plain-a.png",
    "design/dungeon/successors/tiles/plain-a.png",
]
COMMON = (
    "16-bit retro pixel-art top-down dungeon floor tile, one single square slab filling the entire square frame edge to edge, no background visible around it, no border frame beyond the slab's own bevel. "
    "Warm EMBER terracotta palette only: reddish clay and burnt-orange packed earth, darker burnt umber-brown edges, warm amber-orange highlight on the top and LEFT bevel edges, deep dark reddish-brown shading on the bottom and RIGHT bevel edges. "
    "Multiple warm tones, packed-earth speckle, fine pitting, small pits and hairline cracks across the surface. Rounded corners on the slab itself. "
    "Match the reference tiles' pixel scale, crack style and bevel lighting direction exactly, recolouring their tan stone into saturated terracotta clay. "
    "Absolutely no numbers, no letters, no symbols, no characters, no monsters, no objects, no scenery, no walls, no stairs on the tile. Floor only."
)
VARIANTS = {
    "floor-1": COMMON + " Layout: ONE large broad rounded terracotta paver slab occupying the whole tile, with a branching dark crack path running diagonally across it and scattered speckle/pitting.",
    "floor-2": COMMON + " Layout: SMALLER brick-like terracotta pavers in offset staggered horizontal rows inside the same rounded slab outline, dark burnt mortar joints between pavers, each small paver with its own amber top-left highlight and dark bottom-right shade, packed-earth speckle throughout.",
}
key = os.environ["OPENROUTER_API_KEY"]
only = None
import sys
if len(sys.argv) > 1:
    only = sys.argv[1]
total = 0.0
results = []
for variant, prompt in VARIANTS.items():
    if only and variant != only:
        continue
    out = OUTDIR / f"raw-{variant}.png"
    meta_path = OUTDIR / f"{variant}-meta.json"
    if out.exists() and meta_path.exists():
        m = json.loads(meta_path.read_text()); c = (m.get("usage") or {}).get("cost", 0)
        print(f"SKIP existing {variant} cost={c}"); total += c or 0; results.append(m); continue
    refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64.b64encode(pathlib.Path(r).read_bytes()).decode()}"}} for r in REFS]
    payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
    (OUTDIR / f"{variant}-request.json").write_text(json.dumps({"prompt": prompt, "refs": REFS, **CFG}, indent=1))
    req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    print(f"CALL {variant} {MODEL} {CFG['size']} refs={REFS}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read(); status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); status = e.code
        err = body[:4000].decode(errors="replace")
        print(f"HTTP {status} {variant} {err}", flush=True)
        (OUTDIR / f"{variant}-error.json").write_text(err)
        results.append({"variant": variant, "error": err, "status": status}); continue
    data = json.loads(body)
    usage = data.get("usage") or {}; cost = usage.get("cost")
    meta = {"variant": variant, "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": REFS}
    print(json.dumps(meta, indent=1), flush=True)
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
        else:
            print(f"NO IMAGE BYTES {variant} keys={list(item.keys())}", flush=True)
    else:
        print(f"NO DATA {variant} {json.dumps(data)[:2000]}", flush=True)
    meta_path.write_text(json.dumps(meta, indent=1))
    results.append(meta)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
(OUTDIR / "gen-summary.json").write_text(json.dumps({"total_cost": total, "results": results}, indent=1))
print(f"TOTAL cost=${total:.6f}")
