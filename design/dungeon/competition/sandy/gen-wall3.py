import os, json, base64, pathlib, urllib.request, urllib.error
from PIL import Image

# Attempt 3: keep attempt-2 composition/viewpoint (top-down bird's-eye white
# elliptical column tops, fallen drum diagonal, shadows lower-right); ONLY fix
# the sandy ground colour to match floor-1 exactly.
MODEL = "openai/gpt-image-2.6-sunburst"
CFG = {"model": MODEL, "size": "1024x1024", "quality": "medium", "output_format": "png", "background": "opaque", "n": 1}
HERE = pathlib.Path(__file__).resolve().parent
REFS_DISPLAY = [
    "design/dungeon/competition/sandy/wall-attempt2.png",
    "design/dungeon/competition/sandy/floor-1.png",
]
REFS = [HERE / "wall-attempt2.png", HERE / "floor-1.png"]
OUT = HERE / "raw-wall-3.png"
META = HERE / "wall-3-meta.json"
REQ = HERE / "wall-3-request.json"

prompt = (
 "Redraw the first reference tile with the SAME composition and viewpoint: a top-down oblique bird's-eye view looking downward at an angle on a solid impassable barrier of ruined columns across one square slab — "
 "three white limestone column tops as wide flat ellipses with concentric grey rings and radial cracks, short foreshortened stumps of differing heights, a fallen white column drum lying diagonally across the base seen from above, small rubble chips at the bases, dark cast shadows toward the lower-right. "
 "Keep that exact layout, viewpoint and white column shapes. "
 "ONLY change the ground colour: the sandy ground around the columns must match the second reference floor tile EXACTLY — the same warm tan tones, same luminance, same muted sandy palette and fine speckle texture as that floor tile, NOT orange, NOT saturated, NOT darker or redder than the reference sand. "
 "The columns stay white and pale grey limestone, clearly contrasting against the matched sandy ground. "
 "Beveled slab edges with lighter warm highlight top-left and darker shading bottom-right, slightly rounded slab corners, dark outlines, 16-bit pixel art, filling the entire square frame edge to edge. "
 "No front elevation, no tall vertical column fronts. No numbers, no letters, no symbols, no characters, no monsters, no people."
)

if OUT.exists() and META.exists():
    print(f"SKIP existing wall-3 cost={json.loads(META.read_text()).get('cost')}")
    raise SystemExit(0)

key = os.environ["OPENROUTER_API_KEY"]
refs = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{p.read_bytes() and base64.b64encode(p.read_bytes()).decode()}"}} for p in REFS]
payload = {"prompt": prompt, "input_references": refs, "response_format": "b64_json", **CFG}
REQ.write_text(json.dumps({"prompt": prompt, "refs": REFS_DISPLAY, **CFG}, indent=1))
req = urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method="POST")
print(f"CALL wall-3 {MODEL} {CFG['size']} refs={REFS_DISPLAY}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body = r.read(); status = r.status
except urllib.error.HTTPError as e:
    err = e.read()[:4000].decode(errors="replace")
    print(f"HTTP {e.code} {err}", flush=True)
    (HERE / "wall-3-error.json").write_text(err)
    raise SystemExit(1)
data = json.loads(body)
usage = data.get("usage") or {}
cost = usage.get("cost")
meta = {"variant": "wall-3", "status": status, "model": MODEL, "usage": usage, "cost": cost, "cfg": CFG, "prompt": prompt, "refs": REFS_DISPLAY}
META.write_text(json.dumps(meta, indent=1))
print(json.dumps(meta, indent=1), flush=True)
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
