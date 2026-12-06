# -*- coding: utf-8 -*-
"""Focused review sheet: python make_review.py key1 key2 ... (larger cells)"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
PHOTOS = os.path.join(BASE, "photos")
OUT = os.path.join(BASE, "sheets")
os.makedirs(OUT, exist_ok=True)
raw = json.load(open(os.path.join(DATA, "spots_raw.json"), encoding="utf-8"))


def font(sz):
    for p in [r"C:\Windows\Fonts\msjh.ttc", r"C:\Windows\Fonts\arial.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


F_T, F_C, F_S = font(22), font(16), font(13)
CW, CH = 320, 230
keys = sys.argv[1:]
items_all = []
for k in keys:
    rec = raw[k]
    its = []
    for i, c in enumerate(rec["candidates"]):
        if isinstance(c, str):
            c = {"file_title": c, "src": "wiki"}
            f = os.path.join(PHOTOS, "%s_%d.jpg" % (k, i))
        else:
            f = c.get("file") or os.path.join(PHOTOS, "%s_%d.jpg" % (k, i))
        its.append((i, f, c))
    items_all.append((k, its))
maxc = max(len(x[1]) for x in items_all)
W = 30 + maxc * (CW + 14)
H = 40 + len(items_all) * (CH + 44)
sheet = Image.new("RGB", (W, H), (16, 24, 34))
d = ImageDraw.Draw(sheet)
y = 38
for k, its in items_all:
    d.text((14, y - 22), k, font=F_C, fill=(255, 205, 110))
    x = 30
    for i, f, c in its:
        if os.path.exists(f):
            try:
                im = Image.open(f).convert("RGB")
                im.thumbnail((CW, CH))
                sheet.paste(im, (x + (CW - im.width) // 2, y + 24 + (CH - im.height) // 2))
            except Exception as e:
                d.text((x + 6, y + 40), "ERR", font=F_S, fill=(255, 100, 100))
        else:
            d.rectangle([x, y + 24, x + CW, y + 24 + CH], outline=(90, 100, 110))
            d.text((x + 6, y + 40), "missing", font=F_S, fill=(120, 130, 140))
        d.rectangle([x, y + 24, x + CW, y + 24 + CH], outline=(60, 78, 95))
        d.text((x + 5, y + 4), "#%d %s" % (i, (c.get("src") or "")[:7]), font=F_C, fill=(255, 200, 90))
        d.text((x + 5, y + CH + 28), (c.get("file_title") or "")[:42], font=F_S, fill=(140, 165, 185))
        x += CW + 14
    y += CH + 44
p = os.path.join(OUT, "review_%s.png" % "_".join(keys[:3]))
sheet.save(p)
print(p, sheet.size)
