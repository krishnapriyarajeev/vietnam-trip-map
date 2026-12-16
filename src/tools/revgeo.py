"""Reverse-geocode every activity spot with Nominatim (1 request every 1.2 s) and record the distance to its place centre."""
import json, math, sys, time, urllib.request, urllib.parse, glob, os
S = sys.argv[1]; out = sys.argv[2]
items = []
for f in sorted(glob.glob(f"{S}/research/existing-*.json")):
    for p in json.load(open(f))["places"]:
        for a in p["activities"]:
            if a["spot"]: items.append((a["id"], a["t"], p["name"], p["lat"], p["lon"], a["spot"][0], a["spot"][1]))
def km(a, b, c, d):
    r = math.pi / 180; x = (d - b) * r * math.cos((a + c) / 2 * r); y = (c - a) * r
    return round(6371 * math.hypot(x, y), 1)
res = {}
for i, (aid, t, pname, plat, plon, lat, lon) in enumerate(items):
    q = urllib.parse.urlencode({"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 18, "accept-language": "en"})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/reverse?" + q, headers={"User-Agent": "trip-map-check/1.0"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=30))
        res[aid] = {"t": t, "place": pname, "km_from_place": km(plat, plon, lat, lon), "name": d.get("name"), "type": d.get("type"), "addr": d.get("display_name")}
    except Exception as e:
        res[aid] = {"t": t, "place": pname, "error": str(e)}
    time.sleep(1.2)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("done", len(res))
