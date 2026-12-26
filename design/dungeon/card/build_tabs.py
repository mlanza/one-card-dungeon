"""Build Pi Roam judging-tab HTML for a composed card face.

Reads card-{a,b}-v02.html (from build_card.py), embeds every image as a
data URI, and wraps it beside the original face: original LEFT, compose
RIGHT, pinned to the same 345x480 display size, no other text.
Outputs /tmp/tab-{a,b}.html by default (pass an out dir as argv[1]) —
paste each file's contents into a Pi Roam HTML widget, or recreate the
tab from its versioned widget. See RECIPE.md (Reviewing in Pi Roam).
"""
import base64, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parents[2]
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp")
MIME = {".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg"}


def data_uri(path: pathlib.Path) -> str:
    return f"data:{MIME[path.suffix]};base64,{base64.b64encode(path.read_bytes()).decode()}"


def embed(html: str) -> str:
    def repl(m):
        src = m.group(1)
        if src.startswith("http"):
            return m.group(0)
        return f'src="{data_uri((ROOT / src).resolve())}"'
    return re.sub(r'src="([^"]+)"', repl, html)


for face in ("a", "b"):
    gen = (ROOT / f"card-{face}-v02.html").read_text()
    style = re.search(r"<style>(.*?)</style>", gen, re.S).group(1)
    style = re.sub(r"body\{[^}]*\}", "", style)  # card CSS only; wrapper styles the page
    card = embed(gen[gen.index('<div class="card">'):])
    orig = data_uri(REPO / f"images/{face}-side-orig.webp")
    html = f"""<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet"><style>
html,body{{margin:0;padding:0;background:#111}}
.row{{display:flex;gap:12px;align-items:flex-start;padding:0}}
.side{{flex:1 1 0;min-width:0}}
img.orig{{width:345px;height:480px;display:block}}
.zoom{{zoom:.8}}
{style}
.card{{margin:0}}
</style><div class="row"><div class="side"><img class="orig" src="{orig}"></div><div class="side"><div class="zoom">{card}</div></div></div>"""
    out = OUT / f"tab-{face}.html"
    out.write_text(html)
    print("wrote", out, len(html))
