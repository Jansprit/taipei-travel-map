# -*- coding: utf-8 -*-
"""Merge coordinates, curated copy and verified photos into the final single-file HTML."""
import base64, io, json, os, sys
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
from content import CONTENT, CITY, ROUTES  # noqa

DATA = os.path.join(BASE, "data")
PHOTOS = os.path.join(BASE, "photos")
TPL = os.path.join(BASE, "scripts", "template.html")
OUT = os.path.join(BASE, "台北3D旅行地圖.html")

# Final verified coordinates (lat, lon) — cross-checked against Nominatim + Wikipedia + address
COORDS = {
    "taipei101":      (25.03390, 121.56280),
    "sunyatsen":      (25.04000, 121.56000),
    "cpc":            (25.03460, 121.52180),
    "npm":            (25.10130, 121.54870),
    "shilin_night":   (25.08790, 121.52510),
    "ximen":          (25.04210, 121.50660),
    "longshan":       (25.03730, 121.49990),
    "tamsui":         (25.17250, 121.43700),
    "dadaocheng":     (25.05620, 121.51070),
    "ningxia":        (25.05750, 121.51500),
    "bopiliao":       (25.03660, 121.50180),
    "xiangshan":      (25.02900, 121.57000),
    "songshan":       (25.04430, 121.56050),
    "huashan":        (25.04460, 121.52920),
    "beitou":         (25.13670, 121.51030),
    "yuanshan":       (25.07880, 121.52620),
    "shilin_residence": (25.09360, 121.53000),
    "maokong":        (25.03100, 121.54900),
    "baocangyan":     (25.01060, 121.53320),
    "ntm":            (25.04280, 121.51500),
    "sisi":           (25.03150, 121.56200),
    "shida":          (25.01470, 121.53400),
    "yangmingshan":   (25.16550, 121.57500),
}

# verified photo candidate index per spot (chosen after visual contact-sheet review)
PICK = {
    "taipei101": 3, "sunyatsen": 8, "cpc": 5, "npm": 9, "shilin_night": 2,
    "ximen": 3, "longshan": 11, "tamsui": 1, "dadaocheng": 5, "ningxia": 3,
    "bopiliao": 5, "xiangshan": 2, "songshan": 3, "huashan": 2, "beitou": 2,
    "yuanshan": 3, "shilin_residence": 7, "maokong": 3, "baocangyan": 1,
    "ntm": 1, "sisi": 5, "shida": 3, "yangmingshan": 5,
}

MAXW = 760


def encode_photo(path):
    try:
        im = Image.open(path).convert("RGB")
    except Exception:
        return None
    if im.width > MAXW:
        h = int(im.height * MAXW / im.width)
        im = im.resize((MAXW, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=72, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def credit_of(c):
    if isinstance(c, str):
        return "照片來源：" + c[:120] + " ｜ Wikimedia Commons"
    bits = []
    art = (c.get("artist") or "").strip()
    if art:
        bits.append("作者：" + art[:90])
    lic = (c.get("license") or "").strip()
    if lic:
        bits.append("授權：" + lic)
    url = c.get("descurl") or ""
    return " ｜ ".join(bits) + (' ｜ <a href="' + url + '" target="_blank" rel="noopener">Wikimedia Commons 原始檔</a>' if url else "")


PWA_HEAD = """<meta name="theme-color" content="#071320">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="台北散步地圖">"""

PWA_JS = """if(location.protocol.indexOf('http')===0){
  var mfl=document.createElement('link');
  mfl.rel='manifest'; mfl.href='manifest.webmanifest';
  document.head.appendChild(mfl);
  if('serviceWorker' in navigator){
    window.addEventListener('load', function(){
      navigator.serviceWorker.register('sw.js').catch(function(){});
    });
  }
}"""


def main():
    raw = json.load(open(os.path.join(DATA, "spots_raw.json"), encoding="utf-8"))
    spots = []
    missing = []
    for key, (lat, lon) in COORDS.items():
        c = CONTENT.get(key)
        if not c:
            print("!! no copy for", key)
            continue
        rec = raw.get(key, {})
        cands = rec.get("candidates", [])
        chosen = None
        chosen_file = None
        order = [PICK.get(key, 0)] + [i for i in range(len(cands)) if i != PICK.get(key, 0)]
        for i in order:
            if i >= len(cands):
                continue
            cand = cands[i]
            f = (cand.get("file") if isinstance(cand, dict) else None) or os.path.join(PHOTOS, "%s_%d.jpg" % (key, i))
            if os.path.exists(f):
                chosen, chosen_file = cand, f
                break
        photo = None
        if chosen is not None:
            data = encode_photo(chosen_file)
            if data:
                photo = {"data": data, "credit": credit_of(chosen),
                         "title": chosen if isinstance(chosen, str) else chosen.get("file_title", ""),
                         "src": "" if isinstance(chosen, str) else chosen.get("src", "")}
        if photo is None:
            missing.append(key)
        short = c["label"].split("・")[0]
        spots.append({
            "key": key, "label": c["label"], "short": short, "tier": key_tier(key),
            "city": CITY.get(key, "臺北市"), "lat": lat, "lon": lon,
            "tagline": c["tagline"], "highlights": c["highlights"], "tips": c["tips"],
            "address": c["address"], "transit": c["transit"], "duration": c["duration"],
            "cost": c["cost"], "besttime": c["besttime"], "photo": photo,
        })
    if missing:
        print("!! missing photo for:", missing)

    data = {"spots": spots, "routes": ROUTES}
    tpl = open(TPL, encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = tpl.replace("/*__DATA__*/{}", payload)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", OUT, "%.2f MB" % (os.path.getsize(OUT) / 1048576))
    # 線上版（GitHub Pages）另加 PWA：manifest 與 Service Worker 註冊
    online = html.replace("<!--__PWA_HEAD__-->", PWA_HEAD).replace("/*__PWA_JS__*/", PWA_JS)
    idx = os.path.join(BASE, "index.html")
    with open(idx, "w", encoding="utf-8", newline="\n") as f:
        f.write(online)
    print("wrote", idx, "%.2f MB" % (os.path.getsize(idx) / 1048576))


def key_tier(key):
    for r in ROUTES:
        if key in r["steps"]:
            pass
    tier = {"taipei101": "A", "sunyatsen": "A", "cpc": "A", "npm": "A", "shilin_night": "A",
            "ximen": "A", "longshan": "A", "tamsui": "A",
            "dadaocheng": "B", "ningxia": "B", "bopiliao": "B", "xiangshan": "B",
            "songshan": "B", "huashan": "B", "beitou": "B", "yuanshan": "B",
            "shilin_residence": "B", "maokong": "B",
            "baocangyan": "C", "ntm": "C", "sisi": "C", "shida": "C", "yangmingshan": "C"}
    return tier[key]


if __name__ == "__main__":
    main()
