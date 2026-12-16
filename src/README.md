# Source for the Vietnam trip map

`index.html` in the repo root is built from these files. Edit the files here, then build.

## Build

You need Python 3 and Node.js.

```bash
python3 -I src/tools/build.py src . "https://script.google.com/macros/s/AKfycbxYcoErTYiE5S9loPddrGLj1I5u3WGTnoJOYMFvrLBdjbm0N_0PR4p80ZgyEoMJCNHW/exec"
node src/tools/kml.js src/out/check.js vietnam-trip.kml
```

The first command writes `index.html` (and two git-ignored copies). The URL is the sheet script that saves stars; leave it out to build a copy that keeps stars only in the browser. The second command rebuilds the Google Maps file.

## Files

| Path | What it holds |
|---|---|
| `tools/page.src.html` | The page: styles, layout, code, and the data for regions, places, activities, legs and flights |
| `photos/final.json` | Photos for each activity (Wikimedia Commons, with author and license) |
| `photos/spots-final.json` | Map pin `[lat, lon]` for each activity |
| `roads/routes.json`, `roads/roads-svg.json` | Real road routes (OSRM) and main roads (Natural Earth) |
| `out/vn-geo.json` | Country outlines (Natural Earth, world-atlas) |
| `research/` | The December 2026 check: per region, every activity with its sources, the fixes, and a reverse check of each pin |

## Tools

- `build.py`: builds the site from the files above.
- `kml.js`: builds the Google Maps file from the built page's code.
- `acts.js`: lists all activities (used for the sheet's Activities tab).
- `region_files.js`, `build_apply.py`, `apply.js`: the research flow. Export the activities per region, review the research results, and apply fixes and new activities to `page.src.html` and `spots-final.json`.
- `revgeo.py`, `revgeo_new.py`, `geocode.py`: check or find pins with OpenStreetMap Nominatim (1 request per second).
- `photo_search_slow.py`, `photo_retry.py`, `contact.py`, `finalize_new_photos.py`: search Commons, make review sheets, and turn picks into photo data.
- `geo.py`, `roads.py`, `routes.py`: one-time data preparation. They need the world-atlas TopoJSON and Natural Earth road files, which are not stored here.

Opening hours, prices and festival dates change, so check them again before the trip.
