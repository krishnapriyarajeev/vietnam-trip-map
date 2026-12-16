"""Turn the region research results plus my review decisions (review.json) into apply.json for apply.js.
Usage: build_apply.py research_dir review.json out_apply.json"""
import json, sys, re, glob

R, REVIEW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
rv = json.load(open(REVIEW))
fix, spot, remove, add = {}, {}, [], []
seen_ids = set()

def short_when(w):
    w = (w or "").strip()
    if not w: return ""
    parts = re.split(r"(?<=[.!?])\s+", w)
    out = parts[0]
    for p in parts[1:]:
        if len(out) + 1 + len(p) > 110: break
        out += " " + p
    return out.rstrip(".")

for f in sorted(glob.glob(f"{R}/result-*.json")):
    d = json.load(open(f))
    for e in d["existing"]:
        i = e["id"]; o = rv.get("existing", {}).get(i, {})
        if o.get("skip"): continue
        if e["status"] == "remove" and not o.get("keep"):
            remove.append(i); continue
        ch = {k: v for k, v in (e.get("fix") or {}).items() if k in ("t", "d", "f")} if e["status"] == "fix" else {}
        fx = e.get("fix") or {}
        if e["status"] == "fix" and fx.get("lat") is not None and fx.get("lon") is not None and not o.get("nopin"):
            spot[i] = [fx["lat"], fx["lon"]]
        for k in o.get("drop", []): ch.pop(k, None)
        ch.update(o.get("set", {}))
        if ch: fix[i] = ch
    for n in d["new"]:
        o = rv.get("new", {}).get(n["id"], {})
        if o.get("skip"): continue
        a = {"place": n["place"], "id": n["id"], "t": n["t"], "d": n["d"], "g": n["g"],
             "tr": (n.get("try") or "").strip(), "wh": short_when(n.get("when")),
             "lat": n.get("lat"), "lon": n.get("lon")}
        if n["jj"] == "off": a["f"] = "off"
        elif n["jj"] == "check": a["f"] = "check"
        a.update(o.get("set", {}))
        assert a["id"] not in seen_ids, a["id"]; seen_ids.add(a["id"])
        add.append(a)

for i, ch in rv.get("tags", {}).items():
    fix.setdefault(i, {})["g"] = ch

# Write prices one way: "30,000 to 45,000 VND", not "VND 30,000 to 45,000".
PRICE = re.compile(r"VND ([\d][\d.,]*(?:\s*(?:to|-|–)\s*[\d][\d.,]*)?(?: million)?)")
def money(s): return PRICE.sub(r"\1 VND", s) if isinstance(s, str) else s
for ch in fix.values():
    for k in ("t", "d", "tr", "wh"):
        if k in ch: ch[k] = money(ch[k])
for a in add:
    for k in ("t", "d", "tr", "wh"): a[k] = money(a.get(k, ""))
order = rv.get("order", {})
add.sort(key=lambda a: (a["place"], order.get(a["g"].split()[0], 5)))
json.dump({"fix": fix, "spot": spot, "remove": remove, "add": add}, open(OUT, "w"), ensure_ascii=False, indent=1)
print(f"fix {len(fix)}, spot {len(spot)}, remove {remove}, add {len(add)}")
for a in add:
    print(f"{a['id']:20} {a.get('f',''):5} | {a['t']} | wh: {a['wh']} | tr: {a['tr'][:90]}")
