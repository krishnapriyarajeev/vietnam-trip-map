"""Search Wikimedia Commons for each activity, keep 5 good candidates, download small thumbs for review."""
import json, sys, re, time, html, os, urllib.request, urllib.parse, concurrent.futures as cf

QF, OUT, THUMBS = sys.argv[1], sys.argv[2], sys.argv[3]
UA = "TripMapBuilder/1.0 (personal trip planner)"
API = "https://commons.wikimedia.org/w/api.php"
BAD = re.compile(r"(map|logo|flag|coat of arms|seal|diagram|chart|poster|stamp|banknote|locator|plan\b|postcard|\.svg|\.gif|\.tif|scan|document|book|page \d|18\d\d|19[0-6]\d|panorama)", re.I)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:
            time.sleep(2 + i * 3)
    raise RuntimeError("failed " + url)

def search(q):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
         "gsrsearch": q + " filetype:bitmap", "gsrlimit": "15", "prop": "imageinfo",
         "iiprop": "url|size|extmetadata", "iiurlwidth": "330",
         "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl|ObjectName"}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    if "error" in d: raise RuntimeError(d["error"].get("code"))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    out = []
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        t = pg["title"]
        w, h = ii.get("width", 0), ii.get("height", 0)
        if not w or BAD.search(t) or w < 900 or h < 500: continue
        ratio = w / h
        if ratio < 0.65 or ratio > 2.3: continue
        if not t.lower().endswith((".jpg", ".jpeg")): continue
        md = ii.get("extmetadata", {})
        artist = html.unescape(re.sub(r"<[^>]+>", "", md.get("Artist", {}).get("value", ""))).strip()
        artist = re.sub(r"\s+", " ", artist)[:80] or "Unknown author"
        lic = md.get("LicenseShortName", {}).get("value", "")
        lurl = md.get("LicenseUrl", {}).get("value", "")
        thumb = ii.get("thumburl", "").split("?")[0]
        if "/330px-" not in thumb: continue
        out.append({"title": t, "thumb": thumb, "large": thumb.replace("/330px-", "/960px-"),
                    "page": ii.get("descriptionurl", ""), "artist": artist, "license": lic,
                    "licenseUrl": lurl, "w": w, "h": h})
    return out

queries = json.load(open(QF))
result = {}
for aid, qs in queries.items():
    seen, cands = set(), []
    for q in qs:
        try:
            for c in search(q):
                if c["title"] in seen: continue
                seen.add(c["title"]); c["q"] = q; cands.append(c)
        except Exception as e:
            print("ERR", aid, q, e, file=sys.stderr)
        time.sleep(1.6)
    result[aid] = cands[:6]
    print(aid, len(cands), file=sys.stderr)
json.dump(result, open(OUT, "w"), ensure_ascii=False, indent=1)

os.makedirs(THUMBS, exist_ok=True)
jobs = []
for aid, cs in result.items():
    for i, c in enumerate(cs):
        jobs.append((os.path.join(THUMBS, f"{aid}__{i}.jpg"), c["thumb"]))
def dl(job):
    path, url = job
    if os.path.exists(path): return
    try:
        open(path, "wb").write(get(url))
    except Exception as e:
        print("DLERR", path, e, file=sys.stderr)
with cf.ThreadPoolExecutor(4) as ex:
    list(ex.map(dl, jobs))
print("done", len(jobs), file=sys.stderr)
