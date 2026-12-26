import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

# Round 2: extend the round-1 "sandy" family (warm cracked sandstone, same
# palette anchoring -> refs are round-1 finals floor-1/floor-2) with
# floor-3, floor-4, stairs, wall (deteriorating columns).
VARIANTS = {
 "floor-3": ("one square sandstone floor slab made of three wide horizontal stone bands stacked top to bottom like broad flagstone courses, with two dark horizontal grout seams between the bands and short staggered vertical joints, each band in warm sandy tan with its own dark cracks and pitted speckle, beveled outer slab edges with lighter warm highlight along top and left edges and darker shading along bottom and right edges, slightly rounded outer corners, dark outlines, 16-bit pixel art dungeon floor tile filling the entire square frame edge to edge"),
 "floor-4": ("one square sandstone floor slab with one large diamond-shaped central flagstone rotated 45 degrees in the middle, surrounded by four sandy triangular corner pieces, dark seams outlining the diamond, central diamond in slightly lighter warm sandy tan with dark cracks and pitted speckle, corner pieces in matching warm tan with speckle, beveled outer slab edges with lighter warm highlight along top and left edges and darker shading along bottom and right edges, slightly rounded outer corners, dark outlines, 16-bit pixel art dungeon floor tile filling the entire square frame edge to edge"),
 "stairs": ("one square sandstone slab carved into four broad straight stone steps descending from the top of the tile to the bottom, seen from above at a slight angle so each step tread and riser is visible, warm sandy tan treads with lighter warm highlight on the top and left edge of each tread, dark brown shadow bands on each riser, pitted speckle and a few small dark cracks in the stone, beveled outer slab edges with lighter highlight top-left and darker shading bottom-right, slightly rounded outer corners, clearly readable as broad descending stairs across the whole tile, dark outlines, 16-bit pixel art dungeon tile filling the entire square frame edge to edge, no people, no objects"),
 "wall": ("a solid impassable ruined colonnade barrier on one square sandstone slab: a row of three broken sandstone column stumps side by side across the tile, each column made of stacked cracked cylindrical drums of differing heights (tallest in the middle, shortest broken stump on the right), with column bases at the bottom, one fallen cylindrical column segment lying horizontally at the base in front of the columns, small sandy rubble chips scattered at their feet, all warm sandy tan and light brown stone with dark cracks, pitted speckle, lighter warm highlight on the top and left edges and darker shading on the bottom and right edges of every drum, beveled rounded slab edge framing the tile, dark outlines, 16-bit pixel art dungeon wall tile filling the entire square frame edge to edge, heavy solid barrier, no people, no monsters, no numbers"),
}
MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
HERE = pathlib.Path(__file__).resolve().parent
REFS = [str(HERE / "floor-1.png"), str(HERE / "floor-2.png")]
# refs written in request files relative for readability
REFS_DISPLAY = ["design/dungeon/competition/sandy/floor-1.png", "design/dungeon/competition/sandy/floor-2.png"]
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
    prompt = (f"16-bit pixel art dungeon tile, top-down view: {desc}. "
              "Match the reference tiles' warm sandy tan/brown palette, pixel scale, dark outlines, cracked pitted stone texture and bevel shading exactly — same tileset family as the references, freshly drawn. "
              "Absolutely no numbers, no letters, no symbols, no characters, no monsters.")
    refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64.b64encode(pathlib.Path(r).read_bytes()).decode()}"}} for r in REFS]
    payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
    (HERE / f"{variant}-request.json").write_text(json.dumps({"prompt": prompt, "refs": REFS_DISPLAY, **CFG}, indent=1))
    req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    print(f"CALL {variant} {CFG['model']} {CFG['size']} refs={REFS_DISPLAY}", flush=True)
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
    meta = {"variant": variant, "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": REFS_DISPLAY}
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
            meta_path.write_text(json.dumps(meta, indent=1)
            )
            results.append(meta)
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
        else:
            print(f"NO IMAGE BYTES {variant} keys={list(item.keys())}", flush=True)
    else:
        print(f"NO DATA {variant} {json.dumps(data)[:2000]}", flush=True)
    print(f"RUNNING TOTAL cost=${total:.6f}", flush=True)
(HERE / "gen-round2-summary.json").write_text(json.dumps({"total_cost": total, "results": results}, indent=1))
print(f"TOTAL cost=${total:.6f}")
