# -*- coding: utf-8 -*-
"""Cross-check each spot coordinate against Wikipedia infobox + Nominatim."""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
UA = "TaipeiTravelGuideBuilder/1.0 (coordinate verification; python-urllib)"

SPOTS = [
    ("taipei101", "台北101", "台北101"),
    ("sunyatsen", "國父紀念館", "國父紀念館 台北市"),
    ("cpc", "中正紀念堂", "中正紀念堂 台北市"),
    ("npm", "國立故宮博物院", "國立故宮博物院"),
    ("shilin_night", "士林夜市", "士林夜市"),
    ("ximen", "西門紅樓", "西門紅樓"),
    ("longshan", "龍山寺", "龍山寺 廣州街"),
    ("tamsui", "淡水老街", "淡水老街"),
    ("dadaocheng", "迪化街", "迪化街 台北"),
    ("ningxia", "寧夏夜市", "寧夏路 台北"),
    ("bopiliao", "剝皮寮", "剝皮寮歷史街區"),
    ("xiangshan", "象山步道", "象山步道 台北"),
    ("songshan", "松山文創園區", "松山文創園區"),
    ("huashan", "華山1914文創園區", "華山1914文化創意產業園區"),
    ("beitou", "北投地熱谷", "地熱谷 台北"),
    ("yuanshan", "太原五百完人史蹟公園", "太原五百完人史蹟公園"),
    ("shilin_residence", "士林官邸", "士林官邸"),
    ("maokong", "貓空纜車", "貓空纜車站"),
    ("baocangyan", "寶藏巖", "寶藏巖寺"),
    ("ntm", "國立臺灣博物館", "國立臺灣博物館"),
    ("sisi", "四四南村", "四四南村 台北"),
    ("shida", "公館", "公館 台北市"),
    ("yangmingshan", "擎天崗", "擎天崗草原"),
    ("zhishan", "竹子湖", "竹子湖 台北"),
]


def get(url, retries=4, accept="application/json"):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 503):
                time.sleep(12 + 8 * i)
                continue
            time.sleep(3)
        except Exception as e:
            last = e
            time.sleep(3)
    print("   ! fail", last)
    return None


def wiki_coords(title):
    url = "https://zh.wikipedia.org/w/api.php?action=query&format=json&formatversion=2&prop=coordinates&redirects=1&titles=" + urllib.parse.quote(title)
    raw = get(url)
    if not raw:
        return None, None
    d = json.loads(raw.decode("utf-8"))
    pages = d.get("query", {}).get("pages", []) or []
    if not pages:
        return None, None
    co = pages[0].get("coordinates") or []
    if not co:
        return pages[0].get("title"), None
    return pages[0].get("title"), (co[0]["lat"], co[0]["lon"])


def nominatim(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": "4", "accept-language": "zh"})
    raw = get(url)
    if not raw:
        return []
    try:
        return [(float(d["lat"]), float(d["lon"]), d.get("display_name", "")[:70]) for d in json.loads(raw.decode("utf-8"))]
    except Exception:
        return []


out = {}
for key, wtitle, nq in SPOTS:
    wt, wc = wiki_coords(wtitle)
    time.sleep(1.3)
    ng = nominatim(nq)
    time.sleep(1.3)
    out[key] = {"wiki_title": wt, "wiki": wc, "nominatim": ng}
    print("%-18s wiki=%-22s %s" % (key, wt, wc))
    for la, lo, nm in ng:
        print("        osm  %10.5f %10.5f  %s" % (la, lo, nm))
    sys.stdout.flush()

with open(os.path.join(DATA, "coord_check.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("DONE")
