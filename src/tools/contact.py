"""Make review sheets: one row per activity, its candidate photos numbered 0..5."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont

CAND, THUMBS, OUTDIR, TITLES = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
ROWS = int(sys.argv[5]) if len(sys.argv) > 5 else 16
cand = json.load(open(CAND)); titles = json.load(open(TITLES))
os.makedirs(OUTDIR, exist_ok=True)
try:
    font = ImageFont.load_default(size=15); small = ImageFont.load_default(size=13)
except TypeError:
    font = small = ImageFont.load_default()
TH, LW, CW = 96, 210, 150
ids = list(cand.keys())
for s in range(0, len(ids), ROWS):
    chunk = ids[s:s + ROWS]
    img = Image.new("RGB", (LW + 6 * (CW + 6), len(chunk) * (TH + 8) + 8), "white")
    d = ImageDraw.Draw(img)
    for r, aid in enumerate(chunk):
        y = 8 + r * (TH + 8)
        d.text((6, y + 4), aid, fill="black", font=font)
        t = titles.get(aid, "")
        words, line, lines = t.split(), "", []
        for w in words:
            if len(line + " " + w) > 26: lines.append(line); line = w
            else: line = (line + " " + w).strip()
        lines.append(line)
        for i, l in enumerate(lines[:4]):
            d.text((6, y + 24 + i * 16), l, fill="#444", font=small)
        for i, c in enumerate(cand[aid][:6]):
            p = os.path.join(THUMBS, f"{aid}__{i}.jpg")
            x = LW + i * (CW + 6)
            if not os.path.exists(p):
                d.rectangle([x, y, x + CW, y + TH], outline="red"); continue
            try:
                im = Image.open(p).convert("RGB"); im.thumbnail((CW, TH))
                img.paste(im, (x, y))
            except Exception:
                d.rectangle([x, y, x + CW, y + TH], outline="red")
            d.rectangle([x, y, x + 18, y + 18], fill="yellow"); d.text((x + 5, y + 1), str(i), fill="black", font=font)
    img.save(os.path.join(OUTDIR, f"sheet_{s // ROWS + 1:02d}.jpg"), quality=78)
print("sheets", (len(ids) + ROWS - 1) // ROWS)
