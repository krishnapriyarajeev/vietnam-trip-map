"""Turn reviewed picks for the new activities into final-new.json: {activity: [{t, l, a, lic, lu, u}]}.
Each pick is "candidateActivityId:index" inside that region's candidates-new-<region>.json."""
import json, os, sys
P = sys.argv[1]
out = {}
for region in ("north", "coast", "central", "south"):
    pf, cf = f"{P}/picks-new-{region}.json", f"{P}/candidates-new-{region}.json"
    if not (os.path.exists(pf) and os.path.exists(cf)): continue
    cand, picks = json.load(open(cf)), json.load(open(pf))
    for aid, refs in picks.items():
        items, seen = [], set()
        for ref in refs:
            src, i = ref.rsplit(":", 1)
            c = cand[src][int(i)]
            if c["title"] in seen: continue
            seen.add(c["title"])
            items.append({"t": c["thumb"], "l": c["large"], "a": c["artist"], "lic": c["license"], "lu": c["licenseUrl"], "u": c["page"]})
        if items: out[aid] = items[:3]
json.dump(out, open(f"{P}/final-new.json", "w"), ensure_ascii=False)
print(len(out), "new activities with photos;", sum(len(v) for v in out.values()), "photos")
