"""Clip Natural Earth roads to Vietnam, simplify them and the OSRM routes, project to the map's SVG units."""
import json, math, sys, collections

TOPO, ROADS, ROUTES, OUT = sys.argv[1:5]
LON0, LAT1 = 101.6, 23.6
K = math.cos(math.radians(16)); S = 60.0
def proj(lat, lon): return ((lon - LON0) * K * S, (LAT1 - lat) * S)

# --- Vietnam polygons (lon, lat) from world-atlas
topo = json.load(open(TOPO)); sc = topo["transform"]["scale"]; tr = topo["transform"]["translate"]
arcs = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)
def ring(idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(a if not pts else a[1:])
    return pts
vn = next(g for g in topo["objects"]["countries"]["geometries"] if str(g.get("id")) == "704")
rings = [ring(poly[0]) for poly in vn["arcs"]]
rings = [r for r in rings if len(r) > 20]
boxes = [(min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)) for r in rings]
def inside(lon, lat):
    for r, b in zip(rings, boxes):
        if not (b[0] <= lon <= b[2] and b[1] <= lat <= b[3]): continue
        c = False; j = len(r) - 1
        for i in range(len(r)):
            xi, yi = r[i]; xj, yj = r[j]
            if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi: c = not c
            j = i
        if c: return True
    return False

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

def path(latlon_pts):
    return "M" + "L".join("%.1f,%.1f" % proj(la, lo) for la, lo in latlon_pts)

d = json.load(open(ROADS))
classes = collections.defaultdict(list); stats = collections.Counter()
for f in d["features"]:
    g = f["geometry"]; lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
    pr = f["properties"]
    if not any(102.1 <= lo <= 109.6 and 8.3 <= la <= 23.5 for line in lines for lo, la in line): continue
    cls = "major" if (pr.get("expressway") == 1 or pr.get("type") == "Major Highway") else ("main" if (pr.get("scalerank") or 99) <= 7 else "minor")
    for line in lines:
        run = []
        for lo, la in line:
            if inside(lo, la): run.append((lo, la))
            else:
                if len(run) > 1: classes[cls].append(run)
                run = []
        if len(run) > 1: classes[cls].append(run)
    stats[(cls, pr.get("scalerank"))] += 1
print(sorted(stats.items()), file=sys.stderr)
out = {}
for cls, runs in classes.items():
    parts = []
    for r in runs:
        s = dp(r, 0.012)
        if len(s) >= 2: parts.append(path([(la, lo) for lo, la in s]))
    out[cls] = "".join(parts)
    print(cls, len(runs), len(out[cls]), file=sys.stderr)

routes = json.load(open(ROUTES)); rout = {}
for lid, r in routes.items():
    pts = [(lo, la) for la, lo in r["road"]]
    s = dp(pts, 0.004)
    rout[lid] = {"road": path([(la, lo) for lo, la in s]), "km": r["km"],
                 "boat": path(r["boat"]) if r.get("boat") else None,
                 "mid": proj(*r["road"][len(r["road"]) // 2])}
    if r.get("boat"):
        b = r["boat"]; rout[lid]["mid"] = proj((b[0][0] + b[-1][0]) / 2, (b[0][1] + b[-1][1]) / 2) if lid == "hoian-cham" else rout[lid]["mid"]
json.dump({"net": out, "routes": rout}, open(OUT, "w"))
print("routes", sum(len(v["road"]) for v in rout.values()), file=sys.stderr)
