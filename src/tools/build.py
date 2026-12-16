"""Inject map data into the page source; write the Claude page, the standalone file and a check script."""
import json, math, re, sys, os

S = sys.argv[1]; OUTDIR = sys.argv[2]
SHEET_URL = sys.argv[3] if len(sys.argv) > 3 else ""
assert SHEET_URL == "" or SHEET_URL.startswith("https://script.google.com/"), "sheet url"
src = open(f"{S}/tools/page.src.html", encoding="utf-8").read()
geo = json.load(open(f"{S}/out/vn-geo.json"))
net = json.load(open(f"{S}/roads/roads-svg.json"))["net"]
routes = json.load(open(f"{S}/roads/routes.json"))
spots = json.load(open(f"{S}/photos/spots-final.json"))
photos = json.load(open(f"{S}/photos/final.json")) if os.path.exists(f"{S}/photos/final.json") else {}

def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        s, e = st.pop(); ax, ay = pts[s]; bx, by = pts[e]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)
        best, bi = 0, -1
        for i in range(s + 1, e):
            px, py = pts[i]
            d = math.hypot(px - ax, py - ay) if L == 0 else abs(dy * px - dx * py + bx * ay - by * ax) / L
            if d > best: best, bi = d, i
        if best > tol: keep[bi] = True; st += [(s, bi), (bi, e)]
    return [p for p, k in zip(pts, keep) if k]

R = {}
for lid, r in routes.items():
    pts = dp([tuple(p) for p in r["road"]], 0.003)
    R[lid] = {"km": r["km"], "r": [round(v, 4) for p in pts for v in p],
              "b": [round(v, 4) for p in r["boat"] for v in p] if r.get("boat") else None}

def js(o): return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
for key, val in (("GEO", geo), ("PHOTOS", photos), ("NET", net), ("ROUTES", R), ("SPOTS", spots)):
    ph = f"/*{key}*/" + ("null" if key == "GEO" else "{}")
    assert src.count(ph) == 1, key
    src = src.replace(ph, js(val))

assert src.count('/*SHEET_URL*/""') == 1
claude_src = src.replace('/*SHEET_URL*/""', '""')
src = src.replace('/*SHEET_URL*/""', json.dumps(SHEET_URL))
open(f"{OUTDIR}/vietnam-pick-map.html", "w", encoding="utf-8").write(claude_src)
head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}'
        'body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>\n'
        '</head>\n<body>\n')
open(f"{OUTDIR}/vietnam-pick-map-standalone.html", "w", encoding="utf-8").write(head + src + "\n</body>\n</html>\n")
open(f"{OUTDIR}/index.html", "w", encoding="utf-8").write(head + src + "\n</body>\n</html>\n")
open(f"{S}/out/check.js", "w", encoding="utf-8").write(re.search(r"<script>(.*)</script>", src, re.S).group(1))
print("page bytes", len(src.encode()), "photos", sum(len(v) for v in photos.values()), "spots", len(spots), "routes", len(R))
