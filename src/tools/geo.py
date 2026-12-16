"""Decode world-atlas TopoJSON, crop to Vietnam's area, simplify, project to SVG paths."""
import json, math, sys

src, out = sys.argv[1], sys.argv[2]
topo = json.load(open(src))
sc = topo["transform"]["scale"]; tr = topo["transform"]["translate"]

arcs = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc:
        x += dx; y += dy
        pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)

def ring(idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(a if not pts else a[1:])
    return pts

LON0, LON1, LAT0, LAT1 = 101.6, 110.4, 8.2, 23.6
K = math.cos(math.radians(16)); S = 60.0
W = (LON1 - LON0) * K * S; H = (LAT1 - LAT0) * S

def proj(p):
    return ((p[0] - LON0) * K * S, (LAT1 - p[1]) * S)

def area(r):
    a = 0
    for i in range(len(r) - 1):
        a += r[i][0] * r[i+1][1] - r[i+1][0] * r[i][1]
    return abs(a) / 2

def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        s, e = stack.pop()
        ax, ay = pts[s]; bx, by = pts[e]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-12
        best, bi = 0, -1
        for i in range(s + 1, e):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L
            if d > best: best, bi = d, i
        if best > tol:
            keep[bi] = True; stack += [(s, bi), (bi, e)]
    return [p for p, k in zip(pts, keep) if k]

def in_view(r):
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    return max(xs) > LON0 - 1 and min(xs) < LON1 + 1 and max(ys) > LAT0 - 1 and min(ys) < LAT1 + 1

WANT = {"704": "vn", "418": "la", "116": "kh", "764": "th", "156": "cn", "104": "mm"}
res = {}
for g in topo["objects"]["countries"]["geometries"]:
    key = WANT.get(str(g.get("id")))
    if not key: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    d = []
    for poly in polys:
        for ri, r in enumerate(poly):
            pts = ring(r)
            if not in_view(pts): continue
            a = area(pts)
            if key == "vn":
                # keep real islands (Phu Quoc, Con Dao, Cat Ba, Cham, Ly Son); drop specks
                if a < 0.0006: continue
                # Vietnam's own outline stays inside the view; nothing east of 110.4 is drawn
                if min(p[0] for p in pts) > 110.0: continue
                tol = 0.006
            else:
                if a < 0.01: continue
                tol = 0.02
                # clamp neighbours to a box a little larger than the view
                cl = [(min(max(x, LON0 - 0.4), LON1 + 0.4), min(max(y, LAT0 - 0.4), LAT1 + 0.4)) for x, y in pts]
                pts = [p for i, p in enumerate(cl) if i == 0 or p != cl[i - 1]]
                if len(pts) < 4: continue
            m = len(pts) // 2  # closed ring: simplify two halves so the endpoints differ
            pts = dp(pts[:m + 1], tol) + dp(pts[m:], tol)[1:]
            if len(pts) < 4: continue
            pp = [proj(p) for p in pts]
            d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pp) + "Z")
    res[key] = "".join(d)
    print(key, len(res[key]), file=sys.stderr)

json.dump({"w": round(W, 1), "h": round(H, 1), "paths": res,
           "proj": {"lon0": LON0, "lat1": LAT1, "k": K, "s": S}}, open(out, "w"))
print("size", W, H, file=sys.stderr)
