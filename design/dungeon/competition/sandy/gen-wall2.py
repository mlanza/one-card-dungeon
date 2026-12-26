import os, json, base64, pathlib, urllib.request, urllib.error
from PIL import Image

# Round 2 redo, attempt 2: wall tile re-viewpointed top-down oblique.
# WHITE limestone columns (ellipse tops, concentric rings, radial cracks,
# short foreshortened stumps, fallen drum diagonal from above, shadows to
# lower-right) contrasting against the sandy round-1 floor ground.
MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
HERE = pathlib.Path(__file__).resolve().parent
REFS = [str(HERE / "floor-1.png"), str(HERE / "floor-2.png")]
REFS_DISPLAY = ["design/dungeon/competition/sandy/floor-1.png", "design/dungeon/competition/sandy/floor-2.png"]
OUT = HERE / "raw-wall-2.png"
META = HERE / "wall-2-meta.json"
REQ = HERE / "wall-2-request.json"

prompt = (
 "16-bit pixel art dungeon wall tile, STRICTLY top-down oblique bird's-eye view looking downward at an angle, "
 "the same top-down view as the reference floor tiles: a solid impassable barrier of ruined columns across one square sandy sandstone slab. "
 "Show THREE white limestone column tops as wide flat ELLIPSES (foreshortened discs seen from above at an angle) in a row across the tile, "
 "each ellipse with concentric grey rings, radial cracks running outward from the centre, and a short foreshortened stump side visible below each top "
 "so the stumps have differing short heights; the columns are WHITE and pale grey limestone in strong contrast against the warm sandy tan floor ground around them. "
 "One fallen white column drum lies diagonally across the base seen from above, an elongated cylinder with elliptical ends and ring marks, "
 "small white and sandy rubble chips scattered at the column bases, dark cast shadows falling toward the lower-right of every column onto the sand. "
 "Sandy tan cracked pitted ground fills the rest of the slab, beveled slab edges with lighter warm highlight top-left and darker shading bottom-right, "
 "slightly rounded slab corners, dark outlines, multiple warm tan tones in the ground and white/grey tones only in the columns. "
 "IMPORTANT: absolutely NOT a front elevation, no tall vertical column fronts, no upright pillar fronts facing the viewer — we look DOWN on the elliptical tops from above at an angle. "
 "No numbers, no letters, no symbols, no characters, no monsters, no people. Filling the entire square frame edge to edge."
)

if OUT.exists() and META.exists():
    m = json.loads(META.read_text())
    print(f"SKIP existing wall-2 cost={m.get('cost')}")
    raise SystemExit(0)

key = os.environ["OPENROUTER_API_KEY"]
refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64.b64encode(pathlib.Path(r).read_bytes()).decode()}"}} for r in REFS]
payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
REQ.write_text(json.dumps({"prompt": prompt, "refs": REFS_DISPLAY, **CFG}, indent=1))
req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
print(f"CALL wall-2 {MODEL} {CFG['size']} refs={REFS_DISPLAY}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body = r.read(); status = r.status
except urllib.error.HTTPError as e:
    body = e.read(); status = e.code
    err = body[:4000].decode(errors="replace")
    print(f"HTTP {status} {err}", flush=True)
    (HERE / "wall-2-error.json").write_text(err)
    raise SystemExit(1)
data = json.loads(body)
usage = data.get("usage") or {}
cost = usage.get("cost")
meta = {"variant": "wall-2", "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": REFS_DISPLAY}
print(json.dumps(meta, indent=1), flush=True)
META.write_text(json.dumps(meta, indent=1))
item = (data.get("data") or [{}])[0]; raw = None
if item.get("b64_json"): raw = base64.b64decode(item["b64_json"])
elif item.get("url"):
    with urllib.request.urlopen(item["url"], timeout=120) as ir: raw = ir.read()
if not raw:
    print(f"NO IMAGE BYTES keys={list(item.keys())}", flush=True); raise SystemExit(1)
OUT.write_bytes(raw)
im = Image.open(OUT); im.load()
meta["raw_size"] = list(im.size); meta["raw_mode"] = im.mode; meta["raw_bytes"] = len(raw); meta["raw_path"] = str(OUT)
META.write_text(json.dumps(meta, indent=1))
print(f"saved {OUT} {im.size} {im.mode} {len(raw)}B cost=${cost}", flush=True)
