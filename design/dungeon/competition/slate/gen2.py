"""Round 2 slate family: floor-3, floor-4, stairs, wall (rubble). Sunburst via OpenRouter.
Refs anchor EACH tile's motif + my round-1 slate finals anchor the family palette/bevel.
Palette is enforced deterministically in post2.py from round-1 palette.json (unchanged)."""
import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image

MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
OUTDIR = pathlib.Path("design/dungeon/competition/slate")
SLATE = "design/dungeon/competition/slate/floor-1.png"
SLATE2 = "design/dungeon/competition/slate/floor-2.png"

SHARED = (
    "16-bit retro pixel art, top-down view, filling the entire square frame edge to edge, slightly rounded corners, "
    "in the EXACT same family as the dark slate reference tile(s): cold blue-grey slate body (#5a7185 to #2c3b49 tones), "
    "pale cool highlight #c3d3dd along top and left bevel edges, deep shadow #141d24 along bottom and right edges, "
    "near-black green-brown joints and cracks, small damp moss tufts (#4a662f, #6e8f47) only in cracks/joints/gaps, "
    "fine pitting and speckle texture, chunky pixel scale matching the references. "
    "Colour direction overrides any warm tan/brown in the motif references. "
    "Absolutely no numbers, no letters, no symbols, no characters, no monsters, no objects, no scenery."
)

VARIANTS = {
    "floor-3": {
        "desc": "a dark slate floor tile made of FOUR small square slate flags in a 2x2 grid, separated by a near-black green-brown cross-shaped joint (one vertical, one horizontal) meeting at the tile centre, each flag separately beveled with pale top/left edges and dark bottom/right edges, moss tufts clustered at the centre crossing and in the joint corners, light pitting speckle, no long crack.",
        "refs": [SLATE, SLATE2],
    },
    "floor-4": {
        "desc": "a dark slate floor tile made of THREE broad horizontal slate slabs stacked top to bottom, separated by two near-black green-brown horizontal joints that step sideways halfway across, each slab separately beveled (pale top edge, dark bottom edge), moss along the lower joint, one short thin crack in the middle slab only, damp pitting speckle.",
        "refs": [SLATE, SLATE2],
    },
    "stairs": {
        "desc": "a STAIRS tile in one rounded dark slate slab: FOUR broad stone steps descending across the whole tile from the top edge (highest) to the bottom edge (lowest), drawn as four wide horizontal bands, each tread with a pale cool highlight along its top/front edge and each riser in deep dark slate shadow so the steps read instantly from above, bevel highlights on the left edge and shading on the right edge of the slab, a little moss tucked at the bottom step corners, pitting texture. No diagonal crack across the steps.",
        "refs": [SLATE, "design/dungeon/originals/stairs.png"],
    },
    "wall": {
        "desc": "a SOLID IMPASSABLE WALL tile: a heaped PILE OF RUBBLE / BOULDERS filling the entire tile — several large dark slate boulders and shattered slate slabs piled together with near-black green-brown gaps between them, moss tucked into the gaps, cool pale highlight on the upper-left faces of the upper boulders, deep shadow at the base and in the crevices, heavy solid mass with no flat walkable floor showing, pitted rough stone texture.",
        "refs": [SLATE2, "design/dungeon/successors/tiles2/boulder-wall.png"],
    },
}

key = os.environ["OPENROUTER_API_KEY"]
only = sys.argv[1] if len(sys.argv) > 1 else None
total = 0.0; results = []
for variant, spec in VARIANTS.items():
    if only and variant != only: continue
    out = OUTDIR / f"raw-{variant}.png"; meta_path = OUTDIR / f"{variant}-meta.json"
    if out.exists() and meta_path.exists():
        m = json.loads(meta_path.read_text()); c = (m.get("usage") or {}).get("cost", 0)
        print(f"SKIP existing {variant} cost={c}"); total += c or 0; results.append(m); continue
    prompt = SHARED.replace("top-down view,", f"top-down view of {spec['desc']},")
    refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64.b64encode(pathlib.Path(rp).read_bytes()).decode()}"}} for rp in spec["refs"]]
    payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
    (OUTDIR / f"{variant}-request.json").write_text(json.dumps({"prompt": prompt, "refs": spec["refs"], **CFG}, indent=1))
    req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
    print(f"CALL {variant} {MODEL} refs={spec['refs']}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r: body = r.read(); status = r.status
    except urllib.error.HTTPError as e:
        err = e.read()[:4000].decode(errors='replace'); print(f"HTTP {e.code} {variant} {err}", flush=True)
        (OUTDIR / f"{variant}-error.json").write_text(err); results.append({"variant": variant, "error": err, "status": e.code}); continue
    data = json.loads(body); usage = data.get("usage") or {}; cost = usage.get("cost")
    meta = {"variant": variant, "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": spec["refs"]}
    if cost: total += cost
    if data.get("data"):
        item = data["data"][0]; raw = None
        if item.get("b64_json"): raw = base64.b64decode(item["b64_json"])
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as ir: raw = ir.read()
        if raw:
            out.write_bytes(raw); im = Image.open(out); im.load()
            meta["raw_size"] = list(im.size); meta["raw_mode"] = im.mode; meta["raw_bytes"] = len(raw); meta["raw_path"] = str(out)
            print(f"saved {out} {im.size} {im.mode} {len(raw)}B", flush=True)
    meta_path.write_text(json.dumps(meta, indent=1)); results.append(meta)
    print(f"cost=${cost} RUNNING TOTAL=${total:.6f}", flush=True)
(OUTDIR / "gen2-summary.json").write_text(json.dumps({"total_cost": total, "results": results}, indent=1))
print(f"TOTAL cost=${total:.6f}")
