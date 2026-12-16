"""Get real road geometry for each travel leg from the public OSRM router."""
import json, sys, time, urllib.request

OUT = sys.argv[1]
UA = "TripMapBuilder/1.0 (personal trip planner)"
P = {  # lat, lon of road end points
 "hanoi": (21.028, 105.852), "ninhbinh": (20.215, 105.937), "halong": (20.928, 106.988),
 "sapa": (22.336, 103.844), "hagiang": (22.823, 104.984), "mucangchai": (21.851, 104.087),
 "puluong": (20.47, 105.17), "bangioc": (22.855, 106.723), "phongnha": (17.61, 106.31),
 "hue": (16.4637, 107.5909), "haivan": (16.1967, 108.1335), "danang": (16.054, 108.22),
 "hoian": (15.877, 108.327), "cuadai": (15.894, 108.372), "cham": (15.957, 108.517),
 "saky": (15.205, 108.93), "lyson": (15.38, 109.12), "quynhon": (13.776, 109.223),
 "nhatrang": (12.238, 109.196), "dalat": (11.94, 108.458), "muine": (10.933, 108.287),
 "hcmc": (10.776, 106.70), "mekong": (10.045, 105.747), "cattien": (11.425, 107.43),
}
LEGS = [  # id, from, to, via (list of lat/lon), boat tail (lat/lon list after the road part)
 ("hanoi-ninhbinh", "hanoi", "ninhbinh", [], None),
 ("hanoi-halong", "hanoi", "halong", [], None),
 ("hanoi-sapa", "hanoi", "sapa", [], None),
 ("hanoi-hagiang", "hanoi", "hagiang", [], None),
 ("hanoi-mucangchai", "hanoi", "mucangchai", [], None),
 ("hanoi-puluong", "hanoi", "puluong", [], None),
 ("hanoi-bangioc", "hanoi", "bangioc", [], None),
 ("phongnha-hue", "phongnha", "hue", [], None),
 ("hue-haivan", "hue", "haivan", [], None),
 ("haivan-danang", "haivan", "danang", [], None),
 ("danang-hoian", "danang", "hoian", [], None),
 ("hoian-cham", "hoian", "cuadai", [], [P["cham"]]),
 ("danang-lyson", "danang", "saky", [], [P["lyson"]]),
 ("hoian-quynhon", "hoian", "quynhon", [], None),
 ("quynhon-nhatrang", "quynhon", "nhatrang", [], None),
 ("nhatrang-dalat", "nhatrang", "dalat", [], None),
 ("dalat-muine", "dalat", "muine", [], None),
 ("muine-hcmc", "muine", "hcmc", [], None),
 ("hcmc-mekong", "hcmc", "mekong", [], None),
 ("hcmc-cattien", "hcmc", "cattien", [], None),
 # the Ha Giang loop itself: Ha Giang - Quan Ba - Yen Minh - Dong Van - Ma Pi Leng - Meo Vac - Du Gia - Ha Giang
 ("hagiang-loop", "hagiang", "hagiang", [(23.067, 104.995), (23.123, 105.142), (23.276, 105.361), (23.236, 105.405), (23.161, 105.407), (22.935, 105.205)], None),
]

def route(points):
    coords = ";".join(f"{lon},{lat}" for lat, lon in points)
    url = f"https://router.project-osrm.org/route/v1/driving/{coords}?overview=full&geometries=geojson"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.loads(r.read())
            if d.get("code") == "Ok": return d["routes"][0]
        except Exception as e:
            print("retry", e, file=sys.stderr)
        time.sleep(2 + 3 * i)
    raise RuntimeError("no route")

out = {}
for lid, a, b, via, boat in LEGS:
    r = route([P[a]] + via + [P[b]])
    line = [(round(lat, 5), round(lon, 5)) for lon, lat in r["geometry"]["coordinates"]]
    out[lid] = {"road": line, "boat": ([line[-1]] + [(la, lo) for la, lo in boat]) if boat else None,
                "km": round(r["distance"] / 1000), "osrm_h": round(r["duration"] / 3600, 1)}
    print(f"{lid:18s} {out[lid]['km']:5d} km  osrm {out[lid]['osrm_h']} h  pts {len(line)}", file=sys.stderr)
    time.sleep(1.1)
json.dump(out, open(OUT, "w"))
