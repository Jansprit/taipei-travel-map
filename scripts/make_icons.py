# -*- coding: utf-8 -*-
"""產生 PWA 圖示：深藍底 + 金色圖釘 + 三層圖釘長度條（呼應 A/B/C 圖釘高度）。"""
import os
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "icons")

NAVY = (11, 34, 55)
NAVY_2 = (20, 58, 88)
GOLD = (247, 183, 51)
CORAL = (242, 118, 91)
TEAL = (69, 196, 176)
DARK = (9, 25, 41)


def draw_icon(size, maskable=False):
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 背景
    if maskable:
        d.rectangle([0, 0, s, s], fill=NAVY)
    else:
        r = int(s * 0.22)
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=NAVY)
    # 背景光暈
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([int(s * 0.05), int(s * 0.02), int(s * 0.95), int(s * 0.72)],
               fill=(60, 130, 190, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(int(s * 0.10)))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)

    scale = 0.62 if maskable else 0.74
    cx = s * 0.5
    cy = s * (0.36 if maskable else 0.38)
    R = s * scale * 0.245           # 圖釘頭半徑
    top = cy - R * 1.15
    bottom = cy + R * 2.30          # 尖端

    # 圖釘：圓頭 + 尖底
    d.ellipse([cx - R, top, cx + R, top + 2 * R], fill=GOLD)
    d.polygon([(cx - R * 0.72, top + R * 1.10), (cx + R * 0.72, top + R * 1.10),
               (cx, bottom)], fill=GOLD)
    # 中心孔
    hr = R * 0.38
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=DARK)

    # 三層圖釘長度條（A 最高、C 最短）
    bar_h = s * 0.035
    gap = s * 0.018
    base_y = s * 0.865
    widths = [s * 0.20, s * 0.145, s * 0.095]
    colors = [GOLD, CORAL, TEAL]
    x = cx - s * 0.215
    for w, c in zip(widths, colors):
        d.rounded_rectangle([x, base_y - bar_h, x + w, base_y], radius=bar_h / 2, fill=c)
        x += w + gap

    return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    draw_icon(192).save(os.path.join(OUT, "icon-192.png"))
    draw_icon(512).save(os.path.join(OUT, "icon-512.png"))
    draw_icon(512, maskable=True).save(os.path.join(OUT, "maskable-512.png"))
    print("icons written to", OUT)
