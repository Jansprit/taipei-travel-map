# -*- coding: utf-8 -*-
"""Supplementary Commons search for a few spots whose candidates are weak or mismatched."""
import json, os, re, time, urllib.parse, urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
PHOTOS = os.path.join(BASE, "photos")
UA = "TaipeiTravelGuideBuilder/1.0 (supplemental photo search)"

SUP = {
    "sunyatsen": ["國父紀念館 台北", "Chiang Kai-shek Memorial Hall Taipei building"],
    "npm": ["國立故宮博物院 台北", "National Palace Museum Taipei exterior"],
    "tamsui": ["淡水老街", "Tamsui Old Street 淡水"],
    "longshan": ["龍山寺 台北 艋舺", "Longshan Temple Taipei Wan Hua"],
    "shilin_residence": ["士林官邸", "Shilin Residence Taipei"],
    "ntm": ["國立臺灣博物館 台北", "National Taiwan Museum Taipei building"],
    "yangmingshan": ["擎天崗", "Chingtiankeng Yangmingshan grassland"],
    "cpc": ["中正紀念堂", "National Chiang Kai-shek Memorial Hall Taipei"],
    "yuanshan": ["太原五百完人史蹟公園", "Yuanshan Grand Hotel Taipei"],
    "huashan": ["華山1914", "Huashan 1914 Creative Park Taipei"],
}

BAD = re.compile(r"(map|location|flag|logo|icon|diagram|chart|\.svg|portrait|stamp|coin|banner)", re.I)


def get(url, retries=4, accept="application/json"):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(15 + 10 * i); continue
            time.sleep(4)
        except Exception:
            time.sleep(4)
    return None


def clean(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def search(q):
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2"
           "&generator=search&gsrsearch=" + urllib.parse.quote(q) +
           "&gsrnamespace=6&gsrlimit=8&prop=imageinfo"
           "&iiprop=url|extmetadata|size|mime&iiurlwidth=1500")
    raw = get(url)
    if not raw:
        return []
    try:
        d = json.loads(raw.decode("utf-8"))
    except Exception:
        return []
    out = []
    for page in d.get("query", {}).get("pages", []) or []:
        ii = (page.get("imageinfo") or [None])[0]
        if not ii:
            continue
        t = page.get("title", "")
        if BAD.search(t):
            continue
        em = ii.get("extmetadata", {}) or {}
        out.append({
            "file_title": t, "thumb": ii.get("thumburl"), "src": "commons-sup",
            "width": ii.get("width"), "height": ii.get("height"), "mime": ii.get("mime"),
            "artist": clean(em.get("Artist", {}).get("value", ""))[:220],
            "license": clean(em.get("LicenseShortName", {}).get("value", "")),
            "licenseurl": clean(em.get("LicenseUrl", {}).get("value", "")),
            "descurl": ii.get("descriptionurl"),
            "objectname": clean(em.get("ObjectName", {}).get("value", ""))[:220],
            "imagedesc": clean(em.get("ImageDescription", {}).get("value", ""))[:320],
        })
    return out


raw = json.load(open(os.path.join(DATA, "spots_raw.json"), encoding="utf-8"))
for key, queries in SUP.items():
    rec = raw[key]
    existing = {c.get("file_title") for c in rec["candidates"]}
    n = 0
    for q in queries:
        for c in search(q):
            if n >= 6:
                break
            if not c.get("thumb") or c["file_title"] in existing:
                continue
            path = os.path.join(PHOTOS, "%s_sup%d.jpg" % (key, n))
            if not os.path.exists(path):
                rawimg = get(c["thumb"], accept="image/*", retries=3)
                if not rawimg:
                    continue
                with open(path, "wb") as f:
                    f.write(rawimg)
            c["file"] = path
            rec["candidates"].append(c)
            existing.add(c["file_title"])
            n += 1
            print("[sup] %-18s %s" % (key, c["file_title"][:60]))
            time.sleep(0.8)
        if n >= 6:
            break
        time.sleep(1.5)

with open(os.path.join(DATA, "spots_raw.json"), "w", encoding="utf-8") as f:
    json.dump(raw, f, ensure_ascii=False, indent=1)
print("DONE")
