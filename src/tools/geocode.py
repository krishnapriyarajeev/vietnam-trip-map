"""Find each activity's spot with OpenStreetMap Nominatim (1 request per second), inside a box around its place."""
import json, sys, re, time, math, urllib.request, urllib.parse

GQ, SRC, OUT = sys.argv[1:4]
UA = "TripMapBuilder/1.0 (personal trip planner)"
src = open(SRC, encoding="utf-8").read()
# place centres and each activity's place, read from the page source
places = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r'\{ id:"([a-z]+)", r:"[a-z]+", name:"[^"]+",.*?lat:([\d.]+), lon:([\d.]+)', src)}
owner, cur = {}, None
for line in src.splitlines():
    m = re.search(r'\{ id:"([a-z]+)", r:"', line)
    if m: cur = m.group(1)
    for a in re.findall(r'\{id:"([a-z0-9-]+)", t:"', line): owner[a] = cur
gq = json.load(open(GQ, encoding="utf-8"))
SPAN = {"hagiang": 0.8, "phongnha": 0.6, "cham": 0.3, "lyson": 0.3, "condao": 0.4, "phuquoc": 0.6, "mekong": 1.2, "sapa": 0.9, "halong": 0.6, "danang": 0.5, "hoian": 0.5}

def km(a, b):
    t = math.pi / 180; dla = (b[0] - a[0]) * t; dlo = (b[1] - a[1]) * t
    h = math.sin(dla / 2) ** 2 + math.cos(a[0] * t) * math.cos(b[0] * t) * math.sin(dlo / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))

def look(q, c, span):
    p = {"q": q, "format": "jsonv2", "limit": "1", "countrycodes": "vn", "bounded": "1",
         "viewbox": f"{c[1]-span},{c[0]+span},{c[1]+span},{c[0]-span}"}
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(p), headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    time.sleep(1.1)
    return (float(d[0]["lat"]), float(d[0]["lon"]), d[0].get("display_name", "")[:70]) if d else None

out = {}
for aid, qs in gq.items():
    pid = owner[aid]; c = places[pid]; span = SPAN.get(pid, 0.45); hit = None
    for q in qs:
        try:
            hit = look(q, c, span)
        except Exception as e:
            print("ERR", aid, q, e, file=sys.stderr); time.sleep(3)
        if hit: break
    if hit:
        out[aid] = {"lat": round(hit[0], 5), "lon": round(hit[1], 5), "area": False}
        print(f"{aid:14s} {km(c, hit[:2]):6.1f} km from {pid:10s} {hit[2]}", file=sys.stderr)
    else:
        out[aid] = {"lat": c[0], "lon": c[1], "area": True}
        print(f"{aid:14s}  -- town ({pid})", file=sys.stderr)
json.dump(out, open(OUT, "w"), indent=0)
