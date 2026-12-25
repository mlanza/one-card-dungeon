import os, json, base64, sys, urllib.request, urllib.error, pathlib
from PIL import Image
MODEL="openai/gpt-image-2.6-sunburst"
CFG={"model":MODEL,"size":"1024x1024","quality":"medium","output_format":"png","background":"opaque","n":1}
OUTDIR=pathlib.Path("design/monsters/successors/tiles")
WORK=pathlib.Path("design/dungeon/process/walls2")
CEILING=0.35

TILES={
 "stone-block": {
   "raw": "raw-stone-block-v2.png",
   "refs": ["design/dungeon/originals/stone-block.png","design/dungeon/originals/plain-a.png"],
   "prompt": ("16-bit pixel art dungeon wall tile, top-down view, filling the entire square frame edge to edge, "
    "a close clone of the first reference tile with the same layout, proportions, palette and construction, freshly drawn cracks and wear only. "
    "FULL-BLEED grey-blue stone tile: a THICK beveled stone frame filling the tile edge to edge, frame about 16-18 pixels thick on each side at 74-pixel scale, "
    "around a CENTERED inset square panel occupying roughly the middle half of the tile (about 38-42 of 74 pixels wide). "
    "Frame bevel: top and left edges pale blue-grey highlight, bottom and right edges dark charcoal shadow. "
    "Inner panel: flat slate blue-grey, slightly darker than the frame, with subtle thin dark cracks. "
    "Small corner rivets and wear specks on the frame corners. "
    "Palette exactly as in the first reference: grey-blue slate, pale blue-grey highlights, dark blue-grey shadows. "
    "Absolutely NO tan, NO sandy brown, NO beige, NO brown anywhere, no tan floor-like border, no small inset, no cobble stones. "
    "Chunky pixel scale matching the reference tiles exactly. No numbers, no text, no symbols, no objects."),
 },
 "brick-wall-v4": {
   "raw": "raw-brick-wall-v4.png",
   "refs": ["design/dungeon/originals/brick-wall.png","design/dungeon/originals/plain-a.png"],
   "prompt": ("16-bit pixel art dungeon wall tile, top-down view, filling the entire square frame edge to edge, "
    "a close clone of the first reference tile with the same layout, proportions, palette and construction, freshly drawn cracks and wear only. "
    "CRITICAL LAYOUT — EXACTLY 4 ROWS ONLY, countable top to bottom: brick height is one quarter of the tile height (about 16-18 pixels tall at 74-pixel scale), NOT 3 large rows. "
    "Each brick is a regular rounded rectangle roughly twice as wide as tall (about 30-36 pixels wide by 16-18 pixels tall at 74-pixel scale), so each row shows about 2 to 3 bricks with edges cut off. "
    "RUNNING BOND with half-offset alternating rows, like the first reference: row 1 partial-full-partial, row 2 full-full-partial, row 3 partial-full-partial, row 4 full-full-partial, bricks cut off at the tile edges, full-bleed with no border. "
    "DARKER MID-GREY BRICK FACES exactly like the first reference: medium-dark grey faces around #7a7a7a to #8c8c8c, NOT pale, NOT off-white, NOT whitewashed. Only a thin 1-2 pixel pale highlight along the very top edge of each brick and a darker shadowed bottom edge; the face itself stays mid-grey. "
    "Tan-brown mortar joints showing clearly between every brick. "
    "VISIBLE GREEN MOSS: clearly visible vivid green moss specks and small clusters in the mortar joints ONLY, about 10-15 spots, each several pixels across, especially along the horizontal mortar joints between rows and at vertical joints and lower brick corners, like the green moss in the first reference. Moss must be obvious at a glance, not a few invisible pinpricks, and nowhere on brick faces. "
    "Bricks must be perfectly regular rectangles in running bond — absolutely NOT 3 large rows, NOT large slabs, NOT irregular cobblestones, NOT rounded blobs, NOT random-shaped stones, NOT rubble. "
    "Chunky pixel scale matching the reference tiles exactly. No numbers, no text, no symbols, no objects."),
 },
 "brick-wall": {
   "raw": "raw-brick-wall-v3.png",
   "refs": ["design/dungeon/originals/brick-wall.png","design/dungeon/originals/plain-a.png"],
   "prompt": ("16-bit pixel art dungeon wall tile, top-down view, filling the entire square frame edge to edge, "
    "a close clone of the first reference tile with the same layout, proportions, palette and construction, freshly drawn cracks and wear only. "
    "Neat RUNNING BOND brickwork: about 4 rows of regular rounded-rectangle grey bricks, each brick roughly twice as wide as tall "
    "(about 30-36 pixels wide by 16-18 pixels tall at 74-pixel scale), alternating rows half-offset like real brickwork, "
    "bricks cut off at the tile edges so the pattern is full-bleed with no border. "
    "Tan-brown mortar joints showing between every brick. Each brick has a bevel: pale light-grey top and left edge, shadowed grey bottom and right edge. "
    "Sparse tiny green moss specks ONLY in the mortar joints, a few specks nowhere else. "
    "Palette exactly as in the first reference: mid-grey bricks, tan-brown mortar, tiny green moss. "
    "Bricks must be perfectly regular rectangles in running bond — absolutely NOT irregular cobblestones, NOT rounded blobs, NOT random-shaped stones, NOT rubble. "
    "Chunky pixel scale matching the reference tiles exactly. No numbers, no text, no symbols, no objects."),
 },
}

tile=sys.argv[1]
attempt=sys.argv[2] if len(sys.argv)>2 else "1"
conf=TILES[tile]
PROMPT=conf["prompt"]; REFS_PATHS=conf["refs"]

def prior_total():
    tot=0.0; details={}
    for mp in sorted(WORK.glob("*-meta.json")):
        try:
            d=json.loads(mp.read_text()); c=d.get("cost") or 0; tot+=c; details[mp.name]=c
        except Exception: pass
    return tot, details

total,details=prior_total()
print(f"prior total=${total:.6f} {details}", flush=True)
if total>=CEILING:
    print("STOP cost ceiling $0.35"); sys.exit(2)

suffix="" if attempt=="1" else f"-{attempt}"
stem=pathlib.Path(conf["raw"]).stem  # raw-stone-block-v2
out=OUTDIR/conf["raw"]
attempt_copy=WORK/f"{stem}-attempt{attempt}.png"
meta_path=WORK/f"{stem}{suffix}-meta.json"

refs=[]
for p in REFS_PATHS:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})
payload={"prompt":PROMPT,"input_references":refs,"response_format":"b64_json",**CFG}
(WORK/f"{stem}{suffix}-request.json").write_text(json.dumps({"tile":tile,"prompt":PROMPT,"refs":REFS_PATHS,**CFG},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {KEY}" if (KEY:=os.environ.get("OPENROUTER_API_KEY")) else "","Content-Type":"application/json"}, method="POST")
print(f"CALL tile={tile} attempt={attempt} {MODEL}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code
    err=body[:4000].decode(errors='replace')
    print(f"HTTP {status} {err}", flush=True)
    (WORK/f"{stem}{suffix}-error.json").write_text(err)
    meta={"tile":tile,"attempt":attempt,"status":status,"error":err[:1000],"cost":None,"usage":None,"running_total_before":total}
    meta_path.write_text(json.dumps(meta,indent=1)); sys.exit(3 if status==403 else 1)
data=json.loads(body); usage=data.get("usage") or {}; cost=usage.get("cost")
meta={"tile":tile,"attempt":attempt,"status":status,"model":MODEL,"usage":usage,"cost":cost,
      "provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"cfg":CFG,"prompt":PROMPT,"refs":REFS_PATHS}
print(json.dumps(meta,indent=1), flush=True)
if cost: total+=cost
meta["running_total_cost"]=total
meta_path.write_text(json.dumps(meta,indent=1))
if data.get("data"):
    item=data["data"][0]; raw=None
    if item.get("b64_json"): raw=base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as ir: raw=ir.read()
    if raw:
        out.write_bytes(raw); attempt_copy.write_bytes(raw)
        im=Image.open(out); im.load()
        meta.update({"raw_size":list(im.size),"raw_mode":im.mode,"raw_bytes":len(raw),"raw_path":str(out),"attempt_copy":str(attempt_copy)})
        meta_path.write_text(json.dumps(meta,indent=1))
        print(f"saved {out} {im.size} {im.mode} {len(raw)}B total=${total:.6f}", flush=True)
    else: print(f"NO IMAGE BYTES keys={list(item.keys())}", flush=True)
else: print(f"NO DATA {json.dumps(data)[:2000]}", flush=True)
print(f"RUNNING TOTAL cost=${total:.6f}")
