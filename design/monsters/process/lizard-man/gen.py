import os, json, base64, sys, urllib.request, urllib.error, pathlib
PROMPT = "16-bit pixel art game sprite of a lizard man monster in slight profile facing left: long snout, one large yellow eye visible, rust-orange crest spikes on head and down its back, tan segmented belly, brown loincloth with bronze belt buckle, holding a spear upright in front, long tail sweeping back along the ground, clawed feet. Match the reference sprites' pixel-art style, limited palette, dark outlines and shading. Full body, centered, plain transparent background, PNG with alpha. No text, no numbers, no other characters."
refs_paths = [
 "design/monsters/lizardman-profile-v01.png",
 "design/monsters/originals/troll.png",
 "design/monsters/originals/dragon.png",
]
refs=[]
for p in refs_paths:
    b=base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    refs.append({"type":"image_url","image_url":{"url":f"data:image/png;base64,{b}"}})

configs = {
 "gemini-nano-banana-3": {
   "model":"google/gemini-nano-banana-3",
   "resolution":"1K","aspect_ratio":"4:5","background":"transparent","n":1,
 },
 "lizard-man": {
   "model":"openai/gpt-image-2.6-sunburst",
   "size":"768x960","quality":"medium","output_format":"png","background":"transparent","n":1,
 },
}
key=os.environ["OPENROUTER_API_KEY"]
only=sys.argv[1] if len(sys.argv)>1 else None
for short,cfg in configs.items():
    if only and only!=short: continue
    payload={"prompt":PROMPT,"input_references":refs,"response_format":"b64_json",**cfg}
    req=urllib.request.Request("https://openrouter.ai/api/v1/images", data=json.dumps(payload).encode(),
        headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"}, method="POST")
    print(f"CALL {cfg['model']}", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body=r.read(); status=r.status
            headers=dict(r.headers)
    except urllib.error.HTTPError as e:
        body=e.read(); status=e.code; headers=dict(e.headers) if e.headers else {}
        print(f"HTTP {status} {body[:2000].decode(errors='replace')}")
        pathlib.Path(f"design/monsters/process/lizard-man/{short}-error.json").write_text(body.decode(errors='replace'))
        continue
    except Exception as e:
        print(f"ERROR {type(e).__name__}: {e}")
        continue
    print(f"HTTP {status} provider={headers.get('X-Provider-Name')} gen={headers.get('X-Generation-Id')}")
    try:
        data=json.loads(body)
    except Exception as e:
        print("bad json", e, body[:500]); continue
    meta={"status":status,"model":cfg["model"],"provider":headers.get("X-Provider-Name"),"generation_id":headers.get("X-Generation-Id"),
          "usage":data.get("usage"),"created":data.get("created"),"expires_at":data.get("expires_at"),"keys":list(data.keys())}
    print(json.dumps(meta,indent=1))
    pathlib.Path(f"design/monsters/process/lizard-man/{short}-meta.json").write_text(json.dumps(meta,indent=1))
    # also save full usage/mime info without b64
    if data.get("data"):
        item=data["data"][0]
        print("item keys", list(item.keys()), "media_type", item.get("media_type"), "url_present", bool(item.get("url")))
        raw=None
        if item.get("b64_json"):
            raw=base64.b64decode(item["b64_json"])
        elif item.get("url"):
            with urllib.request.urlopen(item["url"], timeout=120) as ir: raw=ir.read()
        if raw:
            out=f"design/monsters/successors/raw-{short}.png"
            pathlib.Path(out).write_bytes(raw)
            print("saved",out,len(raw))
    else:
        print("NO DATA", json.dumps(data)[:2000])
