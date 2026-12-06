# -*- coding: utf-8 -*-
"""Final targeted coordinate verification for the remaining ambiguous spots."""
import json, os, time, urllib.parse, urllib.request, urllib.error

UA = "TaipeiTravelGuideBuilder/1.0 (coordinate verification; python-urllib)"
QUERIES = [
    ("yuanshan_hotel", "圓山大飯店"),
    ("yuanshan_park", "太原五百完人史蹟公園"),
    ("yuanshan_station", "圓山站 台北"),
    ("shilin_residence", "士林官邸 中山北路五段"),
    ("jituan", "劍潭站"),
    ("shilin_station", "士林站 台北捷運"),
    ("gongguan", "公館捷運站"),
    ("maokong_mrt", "貓空站 台北捷運"),
    ("zhinan", "指南宮"),
    ("hongmaocheng", "紅毛城"),
    ("longshan_temple", "艋舺龍山寺"),
    ("tamsui_street", "淡水老街"),
    ("beitou_mrt", "新北投站"),
    ("jiaotong", "國立臺灣師範大學 公館校區"),
]
WIKI = ["圓山大飯店", "太原五百完人史蹟公園", "士林官邸", "龍山寺", "淡水老街", "貓空", "指南宮", "紅毛城"]


def get(url, retries=4):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(12 + 8 * i); continue
            time.sleep(3)
        except Exception:
            time.sleep(3)
    return None


def nom(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": "3", "accept-language": "zh"})
    raw = get(url)
    if not raw:
        return []
    try:
        return [(float(d["lat"]), float(d["lon"]), d.get("display_name", "")[:80]) for d in json.loads(raw.decode("utf-8"))]
    except Exception:
        return []


def wiki(t):
    url = ("https://zh.wikipedia.org/w/api.php?action=query&format=json&formatversion=2&prop=coordinates"
           "&redirects=1&titles=" + urllib.parse.quote(t))
    raw = get(url)
    if not raw:
        return None
    p = (json.loads(raw.decode("utf-8")).get("query", {}).get("pages", []) or [{}])[0]
    co = p.get("coordinates") or []
    return (co[0]["lat"], co[0]["lon"]) if co else None


for t in WIKI:
    print("wiki %-24s %s" % (t, wiki(t)))
    time.sleep(1.4)
for k, q in QUERIES:
    print("osm  %-24s" % k)
    for r in nom(q):
        print("       %10.5f %10.5f  %s" % r)
    time.sleep(1.4)
print("DONE")
