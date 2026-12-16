// Build vietnam-trip.kml from the page's own data and export code, without a browser.
const fs = require("fs"), vm = require("vm");
const [, , checkJs, outFile] = process.argv;
const code = fs.readFileSync(checkJs, "utf8");
const cut = (a, b) => { const i = code.indexOf(a), j = code.indexOf(b, i); if (i < 0 || j < 0) throw new Error("marker " + a); return code.slice(i, j); };
const parts = [
  cut("var GEO = ", "var PJ = "),
  "var PJ = GEO.proj; function XY(lat, lon){ return [(lon - PJ.lon0) * PJ.k * PJ.s, (PJ.lat1 - lat) * PJ.s]; }",
  cut("function esc(s)", "var ICON = "),
  cut("var TAGS = [", "/* ---------------- map drawing"),
  "function legKey(L){ return L[5] || (L[0] + '-' + L[1]); }",
  cut("function nightsText(n)", "var regionsEl"),
  "var mine = new Set();",
  cut("var KC = {", "var inClaude"),
  "out = buildKml(false);"
].join("\n");
const ctx = { out: "" };
vm.runInNewContext(parts, ctx);
fs.writeFileSync(outFile, ctx.out);
console.log("kml bytes", ctx.out.length, "placemarks", (ctx.out.match(/<Placemark>/g) || []).length);
