"""Reverse-geocode the new and moved pins in apply.json with Nominatim (1 request every 1.2 s)."""
import json, sys, time, urllib.request, urllib.parse
A = json.load(open(sys.argv[1])); out = sys.argv[2]
items = [(a["id"], a["t"], a["lat"], a["lon"]) for a in A["add"] if a.get("lat") is not None]
items += [(i, "(moved pin)", ll[0], ll[1]) for i, ll in A["spot"].items()]
res = {}
for aid, t, lat, lon in items:
    q = urllib.parse.urlencode({"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 18, "accept-language": "en"})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/reverse?" + q, headers={"User-Agent": "trip-map-check/1.0"})
    for attempt in range(3):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30))
            res[aid] = {"t": t, "name": d.get("name"), "type": d.get("type"), "addr": d.get("display_name")}; break
        except Exception as e:
            res[aid] = {"t": t, "error": str(e)}; time.sleep(5)
    time.sleep(1.2)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("done", len(res))
