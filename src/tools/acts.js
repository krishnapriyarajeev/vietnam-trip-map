// List every activity from the page data as rows: Activity ID, Activity, Place, Region (north to south order).
const fs = require("fs"), vm = require("vm");
const code = fs.readFileSync(process.argv[2], "utf8");
const cut = (a, b) => { const i = code.indexOf(a), j = code.indexOf(b, i); if (i < 0 || j < 0) throw new Error("marker " + a); return code.slice(i, j); };
const ctx = {};
vm.runInNewContext("function XY(){ return [0, 0]; }\n" + cut("var TAGS = [", "/* ---------------- map drawing") + "\nthis.R = REGIONS; this.P = PLACES;", ctx);
const rname = {}; ctx.R.forEach(r => rname[r.id] = r.name);
const rows = [];
ctx.R.forEach(r => ctx.P.filter(p => p.r === r.id).forEach(p => p.exps.forEach(e => rows.push([e.id, e.t, p.name, rname[p.r]]))));
fs.writeFileSync(process.argv[3], JSON.stringify(rows));
const odd = rows.filter(x => x.some(v => /^[=+\-@']|^\d/.test(String(v))));
console.log("rows", rows.length, "unique ids", new Set(rows.map(x => x[0])).size, "regions", Object.values(rname).join(" | "), "odd", JSON.stringify(odd));
console.log(JSON.stringify(rows.slice(0, 3)));
