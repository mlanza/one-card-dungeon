import os, json, base64, sys, urllib.request, urllib.error, pathlib
PROMPT = "16-bit pixel art game sprite of a long-armed shaggy brute monster, slight profile facing left: a big hunched furry creature with very long arms hanging down past its knees ending in large clawed hands, a small head sunk low between its shoulders with a surprised round-eyed expression and a small underbite, a soft round belly under shaggy fur, wearing only a torn hide wrap around its waist, dragging a short thick club low in its far hand near the ground. It must read as a sturdy higher-tier monster: strong but scruffy and comic, not majestic or fearsome, and weaker-looking than a troll. Match the reference sprites' pixel-art style, limited palette, dark outlines and two-tone shading. Full body fully inside the frame with empty margin on all sides \u2014 do not crop the arms, claws, club, head or feet. Plain transparent background, PNG with alpha channel. No text, no numbers, no other characters, no scenery."
refs_paths = [
 "design/monsters/successors/goblin-sprite.png",
 "design/monsters/successors/lizard-man-sprite.png",
 "design/monsters/originals/troll.png",
]
refs=[]
for p in refs_paths:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})

attempt = sys.argv[1] if len(sys.argv)>1 else "1"
suffix = "" if attempt=="1" else f"-{attempt}"
cfg={"model":"openai/gpt-image-2.6-sunburst","size":"1024x1024","quality":"medium","output_format":"png","background":"transparent","n":1}
outname=f"raw-longarm{suffix}.png"
key=os.environ["OPENROUTER_API_KEY"]
payload={"prompt":PROMPT,"input_references":refs,"response_format":"b64_json",**cfg}
pathlib.Path(f"design/monsters/process/longarm/attempt{attempt}-request.json").write_text(json.dumps({"prompt":PROMPT,"refs":refs_paths,**cfg},indent=1))
req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
    headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
print(f"CALL attempt{attempt} {cfg['model']} {cfg['size']}", flush=True)
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        body=r.read(); status=r.status; headers=dict(r.headers)
except urllib.error.HTTPError as e:
    body=e.read(); status=e.code; headers=dict(e.headers) if e.headers else {}
    print(f"HTTP {status} {body[:3000].decode(errors='replace')}")
    pathlib.Path(f"design/monsters/process/longarm/attempt{attempt}-error.json").write_text(body.decode(errors='replace'))
    sys.exit(1)
print(f"HTTP {status} provider={headers.get('X-Provider-Name')} gen={headers.get('X-Generation-Id')}")
data=json.loads(body)
meta={"attempt":attempt,"status":status,"model":cfg["model"],"provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),"usage":data.get("usage"),"created":data.get("created"),"expires_at":data.get("expires_at"),"keys":list(data.keys()),"cfg":cfg}
print(json.dumps(meta,indent=1))
pathlib.Path(f"design/monsters/process/longarm/attempt{attempt}-meta.json").write_text(json.dumps(meta,indent=1))
if data.get("data"):
    item=data["data"][0]
    print("item keys", list(item.keys()), "media_type", item.get("media_type"), "url_present", bool(item.get("url")))
    raw=None
    if item.get("b64_json"): raw=base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=120) as ir: raw=ir.read()
    if raw:
        out=f"design/monsters/successors/{outname}"
        pathlib.Path(out).write_bytes(raw)
        print("saved",out,len(raw))
else:
    print("NO DATA", json.dumps(data)[:2000]); sys.exit(1)
