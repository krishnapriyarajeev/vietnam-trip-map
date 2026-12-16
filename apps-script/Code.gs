// Vietnam trip picks: saves each person's stars from the map website into the "Picks" tab.
// Paste this into Extensions > Apps Script in the "Vietnam trip picks" sheet, then deploy it as a web app.

const TAB = 'Picks';

function doGet() {
  return json_({ ok: true, people: readPeople_() });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    const id = String(body.id || '');
    if (!/^[a-z0-9]{12,40}$/.test(id)) return json_({ ok: false, error: 'bad id' });
    const name = clean_(body.name, 40);
    const items = (Array.isArray(body.items) ? body.items : [])
      .map(String).filter(function (x) { return /^[a-z0-9-]{2,30}$/.test(x); }).slice(0, 300);
    const row = [id, safe_(name), items.join(','), safe_(clean_(body.titles, 20000)), safe_(clean_(body.places, 2000)),
                 Utilities.formatDate(new Date(), 'Asia/Kolkata', 'yyyy-MM-dd HH:mm') + ' IST'];
    const sh = SpreadsheetApp.getActive().getSheetByName(TAB);
    const last = sh.getLastRow();
    const ids = last > 1 ? sh.getRange(2, 1, last - 1, 1).getValues().map(function (r) { return String(r[0]); }) : [];
    const at = ids.indexOf(id);
    if (at >= 0) sh.getRange(at + 2, 1, 1, row.length).setValues([row]);
    else sh.appendRow(row);
    return json_({ ok: true, you: pub_(id), people: readPeople_() });
  } finally {
    lock.releaseLock();
  }
}

function readPeople_() {
  const sh = SpreadsheetApp.getActive().getSheetByName(TAB);
  const last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, 3).getValues()
    .filter(function (r) { return r[0]; })
    .map(function (r) { return { id: pub_(String(r[0])), name: String(r[1]), items: String(r[2]).split(',').filter(String) }; });
}

// The Person ID column is each browser's private key: only that browser can change its row.
// Visitors see only this public id, a short SHA-256 hash that cannot be turned back into the key.
function pub_(id) {
  return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, id, Utilities.Charset.UTF_8)
    .slice(0, 8).map(function (b) { return ('0' + (b & 255).toString(16)).slice(-2); }).join('');
}

// Text that starts with = + - @ would run as a formula in the sheet; store it as plain text.
function safe_(s) { return /^[=+\-@]/.test(s) ? "'" + s : s; }
function clean_(v, max) { return String(v || '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, max); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
