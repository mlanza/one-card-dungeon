import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

# Competition entry "sandy": warm cracked SANDSTONE floor slabs.
# Recipe follows proven tiles-gen / tiles2-gen: Sunburst via OpenRouter,
# opaque edge-to-edge fill, refs = original plain-a + successor plain-a.
VARIANTS = {
 "floor-1": ("one broad single sandstone floor slab, warm sandy tan and light brown stone filling the square frame edge to edge, a few dark jagged crack lines crossing it, pitted speckle texture, beveled slab edges with a lighter warm highlight along the top and left edges and darker shading along the bottom and right edges, slightly rounded slab corners, multiple warm tan/brown tones, dark outlines, 16-bit pixel art"),
 "floor-2": ("one square sandstone floor slab split into four large flagstones in a 2x2 arrangement with dark grout joints between them, warm sandy tan and light brown stone filling the square frame edge to edge, each flagstone with its own small dark cracks and pitted speckle texture, beveled outer slab edges with a lighter warm highlight along the top and left edges and darker shading along the bottom and right edges, slightly rounded outer corners, multiple warm tan/brown tones, dark outlines, 16-bit pixel art"),
}
MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
HERE = pathlib.Path(__file__).resolve().parent
REFS = ["design/dungeon/originals/plain-a.png", "design/dungeon/successors/tiles/plain-a.png"]
key = os.environ["OPENROUTER_API_KEY"]
total = 0.0
results = []
only = sys.argv[1] if len(sys.argv) > 1 else None
for variant, desc in VARIANTS.items():
    if only and variant != only:
        continue
    out = HERE / f"raw-{variant}.png"
    meta_path = HERE / f"{variant}-meta.json"
    if out.exists() and meta_path.exists():
        m = json.loads(meta_path.read_text()); c = (m.get("usage") or {}).get("cost", 0)
        print(f"SKIP existing {variant} cost={c}"); total += c or 0; results.append(m); continue
    prompt = (f"16-bit pixel art dungeon floor tile, top-down view, {desc}. "
              "Match the reference tiles' warm sandy palette, pixel scale, outline and cracked-stone shading style — fresher and cleaner than the references, same tileset family. "
              "Floor only: absolutely no numbers, no letters, no symbols, no characters, no monsters, no objects, no scenery, no walls, no stairs on the tile.")
    refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64.b64encode(pathlib.Path(r).read_bytes()).decode()}"}} for r in REFS]
    payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
    (HERE / f"{variant}-request.json").write_text(json.dumps({"prompt": prompt, "refs": REFS, **CFG}, indent=1))
    req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    print(f"CALL {variant} {CFG['model']} {CFG['size']} refs={REFS}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read(); status = r.status
    except urllib.error.HTTPError as e:
        body = e.read(); status = e.code
        err = body[:4000].decode(errors="replace")
        print(f"HTTP {status} {variant} {err}", flush=True)
        (HERE / f"{variant}-error.json").write_text(err)
        results.append({"variant": variant, "error": err, "status": status}); continue
    data = json.loads(body)
    usage = data.get("usage") or {}
    cost = usage.get("cost")
    meta = {"variant": variant, "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": REFS}
    print(json.dumps(meta, indent=1), flush=True)
    meta_path.write_text(json.dumps(meta, indent=1))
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
            meta_path.write_text(json.dumps(meta, indent=1))
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else:
            print(f"NO IMAGE BYTES {variant} keys={list(item.keys())}", flush=True)
    else:
        print(f"NO DATA {variant} {json.dumps(data)[:2000]}", flush=True)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
(HERE / "gen-summary.json").write_text(json.dumps({"total_cost": total, "results": results}, indent=1))
print(f"TOTAL cost=${total:.6f}")
