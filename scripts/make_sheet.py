# -*- coding: utf-8 -*-
"""Build a numbered contact sheet of candidate photos for visual verification."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
PHOTOS = os.path.join(BASE, "photos")
OUT = os.path.join(BASE, "sheets")
os.makedirs(OUT, exist_ok=True)

raw = json.load(open(os.path.join(DATA, "spots_raw.json"), encoding="utf-8"))
keys = list(raw.keys())

def font(sz):
    for p in [r"C:\Windows\Fonts\msjh.ttc", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\arial.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()

F_TITLE = font(20)
F_CELL = font(14)
F_SMALL = font(12)

CELL_W, CELL_H = 230, 172
PER_SHEET = 8

def build(part):
    group = keys[part*PER_SHEET:(part+1)*PER_SHEET]
    if not group:
        return None
    rows = []
    for k in group:
        rec = raw[k]
        items = []
        for i, c in enumerate(rec["candidates"]):
            if isinstance(c, str):
                f = os.path.join(PHOTOS, "%s_%d.jpg" % (k, i))
                c = {"file_title": c, "src": "wiki"}
            else:
                f = c.get("file") or os.path.join(PHOTOS, "%s_%d.jpg" % (k, i))
            items.append((i, f, c))
        rows.append((k, rec, items))
    maxc = max(len(r[2]) for r in rows) or 1
    W = 40 + maxc*(CELL_W+12)
    H = 40 + len(rows)*(CELL_H+46)
    sheet = Image.new("RGB", (W, H), (18, 26, 36))
    d = ImageDraw.Draw(sheet)
    d.text((16, 12), "candidate photos  —  part %d" % (part+1), font=F_TITLE, fill=(255, 210, 120))
    y = 40
    for k, rec, items in rows:
        d.text((16, y), "%s  (%s)  lat=%s lon=%s" % (k, rec.get("resolved_title",""), rec.get("wiki_lat"), rec.get("wiki_lon")),
               font=F_CELL, fill=(190, 215, 235))
        x = 40
        for i, f, c in items:
            if os.path.exists(f):
                try:
                    im = Image.open(f).convert("RGB")
                    im.thumbnail((CELL_W, CELL_H))
                    ox = x + (CELL_W-im.width)//2
                    oy = y + 26 + (CELL_H-im.height)//2
                    sheet.paste(im, (ox, oy))
                except Exception as e:
                    d.text((x+6, y+40), "ERR %s" % e, font=F_SMALL, fill=(255,120,120))
            else:
                d.rectangle([x, y+26, x+CELL_W, y+26+CELL_H], outline=(80,90,100))
            d.rectangle([x, y+26, x+CELL_W, y+26+CELL_H], outline=(70, 85, 100))
            tag = "#%d %s" % (i, (c.get("src") or "")[:6])
            d.text((x+4, y+6), tag, font=F_CELL, fill=(255, 200, 90))
            d.text((x+4, y+CELL_H+30), (c.get("file_title") or "")[:30], font=F_SMALL, fill=(150, 170, 190))
            x += CELL_W+12
        y += CELL_H+46
    p = os.path.join(OUT, "sheet_%d.png" % (part+1))
    sheet.save(p)
    print(p, sheet.size)
    return p

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for i in range(n):
        build(i)
