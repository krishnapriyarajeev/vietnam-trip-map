// Apply reviewed research to the page data: fix, remove and add activities, and update map pins.
// Usage: node apply.js page.src.html spots-final.json apply.json  (rewrites the page and spots files in place)
const fs = require("fs"), vm = require("vm");
const [, , pageFile, spotsFile, applyFile] = process.argv;
const page = fs.readFileSync(pageFile, "utf8");
const start = page.indexOf("var PLACES = [");
const end = page.indexOf("\n];", start) + 3;
const ctx = {}; vm.runInNewContext(page.slice(start, end) + "\nthis.P = PLACES;", ctx);
const P = ctx.P;
const spots = JSON.parse(fs.readFileSync(spotsFile, "utf8"));
const A = JSON.parse(fs.readFileSync(applyFile, "utf8"));
const EXP_ORDER = ["id", "t", "d", "g", "tr", "wh", "w", "f"];
const byId = {}; P.forEach(p => p.exps.forEach(e => byId[e.id] = { e, p }));
let n = { fix: 0, remove: 0, spot: 0, add: 0 };

for (const [id, ch] of Object.entries(A.fix || {})) {
  const x = byId[id]; if (!x) throw new Error("fix: no activity " + id);
  for (const [k, v] of Object.entries(ch)) { if (v === null) delete x.e[k]; else x.e[k] = v; }
  n.fix++;
}
for (const id of A.remove || []) {
  const x = byId[id]; if (!x) throw new Error("remove: no activity " + id);
  x.p.exps = x.p.exps.filter(e => e.id !== id); delete spots[id]; delete byId[id]; n.remove++;
}
for (const [id, ll] of Object.entries(A.spot || {})) {
  if (!byId[id]) throw new Error("spot: no activity " + id);
  if (ll === null) delete spots[id]; else spots[id] = [+ll[0].toFixed(5), +ll[1].toFixed(5)];
  n.spot++;
}
const placeById = {}; P.forEach(p => placeById[p.id] = p);
for (const a of A.add || []) {
  const p = placeById[a.place]; if (!p) throw new Error("add: no place " + a.place);
  if (byId[a.id]) throw new Error("add: duplicate id " + a.id);
  if (!/^[a-z0-9-]{2,30}$/.test(a.id)) throw new Error("add: bad id " + a.id);
  const e = {}; EXP_ORDER.forEach(k => { if (a[k] !== undefined && a[k] !== null && a[k] !== "") e[k] = a[k]; });
  p.exps.push(e); byId[a.id] = { e, p };
  if (a.lat != null && a.lon != null) spots[a.id] = [+(+a.lat).toFixed(5), +(+a.lon).toFixed(5)];
  n.add++;
}

const val = v => Array.isArray(v) ? "[" + v.map(val).join(",") + "]" : JSON.stringify(v);
const obj = (o, keys) => "{" + keys.filter(k => o[k] !== undefined).map(k => k + ":" + val(o[k])).join(", ") + "}";
let out = "var PLACES = [\n";
P.forEach((p, i) => {
  const head = Object.keys(p).filter(k => !["famous", "wxNote", "access", "exps"].includes(k));
  out += " { " + head.map(k => k + ":" + val(p[k])).join(", ") + ",\n";
  out += "   famous:" + val(p.famous) + ",\n   wxNote:" + val(p.wxNote) + ",\n   access:" + val(p.access) + ",\n   exps:[\n";
  out += p.exps.map(e => {
    const extra = Object.keys(e).filter(k => !EXP_ORDER.includes(k));
    return "    " + obj(e, EXP_ORDER.concat(extra));
  }).join(",\n") + "\n ]}" + (i < P.length - 1 ? "," : "") + "\n";
});
out += "];";
fs.writeFileSync(pageFile, page.slice(0, start) + out + page.slice(end));
fs.writeFileSync(spotsFile, JSON.stringify(spots));
console.log(JSON.stringify(n), "activities", Object.keys(byId).length, "spots", Object.keys(spots).length);
