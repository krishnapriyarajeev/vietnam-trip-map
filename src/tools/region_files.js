// Write one JSON file per region with its places and current activities (with map spot coordinates), for the research step.
const fs = require("fs"), vm = require("vm");
const [, , checkJs, spotsJson, outDir] = process.argv;
const code = fs.readFileSync(checkJs, "utf8");
const cut = (a, b) => { const i = code.indexOf(a), j = code.indexOf(b, i); return code.slice(i, j); };
const ctx = {}; vm.runInNewContext("function XY(){ return [0,0]; }\n" + cut("var TAGS = [", "/* ---------------- map drawing") + "\nthis.R = REGIONS; this.P = PLACES;", ctx);
const spots = JSON.parse(fs.readFileSync(spotsJson, "utf8"));
ctx.R.forEach(r => {
  const places = ctx.P.filter(p => p.r === r.id).map(p => ({ id: p.id, name: p.name, vn: p.vn, lat: p.lat, lon: p.lon,
    activities: p.exps.map(e => Object.assign({ id: e.id, t: e.t, d: e.d, g: e.g }, e.f ? { f: e.f } : {}, spots[e.id] ? { spot: spots[e.id] } : { spot: null })) }));
  fs.writeFileSync(`${outDir}/existing-${r.id}.json`, JSON.stringify({ region: r.name, places }, null, 1));
  console.log(r.id, places.map(p => p.id + "(" + p.activities.length + ")").join(" "));
});
