"""Re-run Commons searches for activities with fewer than 3 candidates, slowly, waiting when Commons says it is busy.
Usage: photo_retry.py queries.json candidates.json thumbs_dir"""
import json, sys, time, os, importlib.util
QF, CF, THUMBS = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(os.path.dirname(__file__), "photo_search_slow.py")).read()
src = src.split("queries = json.load")[0]          # reuse get() and search() only
ns = {"__name__": "lib"}; sys_argv = sys.argv; sys.argv = ["x", "", "", ""]; exec(src, ns); sys.argv = sys_argv
queries = json.load(open(QF)); cands = json.load(open(CF)) if os.path.exists(CF) else {}
for aid, qs in queries.items():
    have = cands.get(aid, [])
    if len(have) >= 3: continue
    seen = {c["title"] for c in have}
    for q in qs:
        for attempt in range(5):
            try:
                for c in ns["search"](q):
                    if c["title"] not in seen: seen.add(c["title"]); c["q"] = q; have.append(c)
                break
            except Exception as e:
                print("busy", aid, q, attempt, str(e)[:60], file=sys.stderr); time.sleep(15 + attempt * 15)
        time.sleep(5)
    cands[aid] = have[:6]
    print(aid, len(have), file=sys.stderr)
    json.dump(cands, open(CF, "w"), ensure_ascii=False, indent=1)
os.makedirs(THUMBS, exist_ok=True)
for aid, cs in cands.items():
    for i, c in enumerate(cs):
        p = os.path.join(THUMBS, f"{aid}__{i}.jpg")
        if not os.path.exists(p):
            try: open(p, "wb").write(ns["get"](c["thumb"])); time.sleep(0.5)
            except Exception as e: print("DLERR", p, e, file=sys.stderr)
print("done", file=sys.stderr)
