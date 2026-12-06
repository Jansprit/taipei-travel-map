# -*- coding: utf-8 -*-
"""Fetch per-spot wiki info, Nominatim geo, Commons photos + license metadata."""
import json, os, re, time, urllib.parse, urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
PHOTOS = os.path.join(BASE, "photos")
os.makedirs(DATA, exist_ok=True)
os.makedirs(PHOTOS, exist_ok=True)

UA = "TaipeiTravelGuideBuilder/1.0 (offline travel map project; python-urllib)"

# key, wiki title, tier, nominatim query, commons search query
SPOTS = [
    ("taipei101", "台北101", "A", "台北101", "Taipei 101 tower"),
    ("sunyatsen", "國父紀念館", "A", "國父紀念館 台北", "Chiang Kai-shek Memorial Hall Taipei"),
    ("cpc", "中正紀念堂", "A", "中正紀念堂", "National Chiang Kai-shek Memorial Hall Taipei"),
    ("npm", "國立故宮博物院", "A", "國立故宮博物院", "National Palace Museum Taipei"),
    ("shilin_night", "士林夜市", "A", "士林夜市", "Shilin Night Market Taipei"),
    ("ximen", "西門紅樓", "A", "西門紅樓", "Red House Theater Ximending"),
    ("longshan", "龍山寺", "A", "龍山寺 台北", "Longshan Temple Taipei"),
    ("tamsui", "淡水老街", "A", "淡水老街", "Tamsui Old Street"),
    ("dadaocheng", "迪化街", "B", "迪化街", "Dadaocheng Dihua Street Taipei"),
    ("ningxia", "寧夏夜市", "B", "寧夏夜市", "Ningxia night market Taipei"),
    ("bopiliao", "剝皮寮", "B", "剝皮寮", "Bopiliao Historical Block Taipei"),
    ("xiangshan", "象山步道", "B", "象山 台北", "Mount Xiangshan Taipei trail"),
    ("songshan", "松山文創園區", "B", "松山文創園區", "Songshan Cultural and Creative Park"),
    ("huashan", "華山1914文創園區", "B", "華山1914文創園區", "Huashan 1914 Creative Park Taipei"),
    ("beitou", "地熱谷", "B", "地熱谷", "Beitou Geothermal Valley"),
    ("yuanshan", "太原五百完人史蹟公園", "B", "太原五百完人史蹟公園", "Yuanshan Grand Hotel Taipei"),
    ("shilin_residence", "士林官邸", "B", "士林官邸", "Shilin Residence Taipei"),
    ("maokong", "貓空纜車", "B", "貓空纜車", "Maokong Gondola"),
    ("baocangyan", "寶藏巖", "C", "寶藏巖", "Baocangyan Treasure Temple Taipei"),
    ("ntm", "國立臺灣博物館", "C", "國立臺灣博物館", "National Taiwan Museum Taipei"),
    ("sisi", "四四南村", "C", "四四南村", "44 Village Taipei"),
    ("shida", "公館", "C", "公館 台北", "Gongguan night market Taipei"),
    ("yangmingshan", "擎天崗", "C", "擎天崗", "Ching-Tian-Keng grassland Yangmingshan"),
]


def get(url, headers=None, retries=5, sleep=3.0):
    h = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        h.update(headers)
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 503):
                time.sleep(10 + 8 * i)
                continue
            time.sleep(sleep * (i + 1))
        except Exception as e:  # noqa
            last = e
            time.sleep(sleep * (i + 1))
    print("   ! request failed:", last)
    return None


def api(host, params, retries=5):
    params = dict(params)
    params["format"] = "json"
    params["formatversion"] = "2"
    url = "https://%s/w/api.php?%s" % (host, urllib.parse.urlencode(params))
    raw = get(url, retries=retries)
    if not raw:
        return {}
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as e:
        print("   ! json fail", e)
        return {}


BAD_NAME = re.compile(r"(map|location|flag|logo|icon|coat of arms|banner|diagram|chart|\.svg|plan of|seal|emblem)", re.I)


def clean_html(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", "", s)
    for a, b in [("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&#39;", "'"), ("&lt;", "<"), ("&gt;", ">")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def wiki_page(title):
    d = api("zh.wikipedia.org", {
        "action": "query", "titles": title, "redirects": "1",
        "prop": "coordinates|pageimages|images|extracts",
        "piprop": "original|name", "pilicense": "free",
        "imlimit": "25", "explaintext": "1", "exintro": "1", "exsectionformat": "plain",
    })
    pages = d.get("query", {}).get("pages", []) or []
    return pages[0] if pages else {}


def commons_search(query):
    d = api("commons.wikimedia.org", {
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrnamespace": "6", "gsrlimit": "6",
        "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": "1500",
    })
    out = []
    for page in (d.get("query", {}).get("pages", []) or []):
        ii = (page.get("imageinfo") or [None])[0]
        if not ii:
            continue
        em = ii.get("extmetadata", {}) or {}

        def g(k, _em=em):
            return clean_html(_em.get(k, {}).get("value", ""))
        out.append({
            "file_title": page.get("title"), "thumb": ii.get("thumburl"), "full": ii.get("url"),
            "width": ii.get("width"), "height": ii.get("height"), "mime": ii.get("mime"),
            "artist": g("Artist")[:220], "credit": g("Credit")[:220],
            "license": g("LicenseShortName"), "licenseurl": g("LicenseUrl"),
            "descurl": ii.get("descriptionurl"), "objectname": g("ObjectName")[:220],
            "imagedesc": g("ImageDescription")[:320], "src": "commons-search",
        })
    return out


def nominatim(q):
    url = "https://nominatim.openstreetmap.org/search?%s" % urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": "4", "addressdetails": "0", "accept-language": "zh,en"})
    raw = get(url, headers={"Accept": "application/json"})
    if not raw:
        return []
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception:
        return []
    return [{"lat": float(d["lat"]), "lon": float(d["lon"]), "name": d.get("display_name", "")[:120],
             "type": d.get("type", ""), "cls": d.get("class", "")} for d in data]


def main():
    out = {}
    for key, title, tier, geo_q, cs_q in SPOTS:
        rec = {"key": key, "wiki_title": title, "tier": tier, "candidates": [], "photos": []}
        p = wiki_page(title)
        if p:
            rec["resolved_title"] = p.get("title")
            co = p.get("coordinates") or []
            if co:
                rec["wiki_lat"], rec["wiki_lon"] = co[0]["lat"], co[0]["lon"]
            rec["extract"] = clean_html(p.get("extract", ""))[:1200]
            pi = p.get("pageimage") or ""
            if pi:
                rec["candidates"].append({"file_title": pi, "src": "wiki-lead"})
            for im in p.get("images", []) or []:
                t = im.get("title", "")
                if not t.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                if BAD_NAME.search(t):
                    continue
                rec["candidates"].append({"file_title": t, "src": "wiki-gallery"})
        time.sleep(1.2)

        geo = nominatim(geo_q)
        rec["geo_candidates"] = geo
        time.sleep(1.2)

        for c in commons_search(cs_q):
            if c.get("thumb"):
                rec["candidates"].append(c)
        time.sleep(1.2)

        # de-dup by file title, keep first 6
        seen, cands = set(), []
        for c in rec["candidates"]:
            ft = c.get("file_title")
            if not ft or ft in seen:
                continue
            seen.add(ft)
            cands.append(c)
        rec["candidates"] = cands[:6]
        out[key] = rec
        gtxt = " | ".join("%s(%s,%s)" % (g["name"][:40], g["lat"], g["lon"]) for g in geo[:3])
        print("[spot] %-18s wiki=%s/%s cands=%d\n        geo: %s" % (
            key, rec.get("wiki_lat"), rec.get("wiki_lon"), len(rec["candidates"]), gtxt or "(none)"))

    # metadata for candidate files lacking it
    need = []
    for rec in out.values():
        for c in rec["candidates"]:
            if not c.get("thumb"):
                need.append(c["file_title"])
    if need:
        for i in range(0, len(need), 40):
            d = api("commons.wikimedia.org", {
                "action": "query", "titles": "|".join(need[i:i + 40]),
                "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": "1500",
            })
            for page in d.get("query", {}).get("pages", []) or []:
                ii = (page.get("imageinfo") or [None])[0]
                if not ii:
                    continue
                em = ii.get("extmetadata", {}) or {}

                def g(k, _em=em):
                    return clean_html(_em.get(k, {}).get("value", ""))
                meta = {"thumb": ii.get("thumburl"), "full": ii.get("url"),
                        "width": ii.get("width"), "height": ii.get("height"), "mime": ii.get("mime"),
                        "artist": g("Artist")[:220], "credit": g("Credit")[:220],
                        "license": g("LicenseShortName"), "licenseurl": g("LicenseUrl"),
                        "descurl": ii.get("descriptionurl"), "objectname": g("ObjectName")[:220],
                        "imagedesc": g("ImageDescription")[:320]}
                for rec in out.values():
                    for c in rec["candidates"]:
                        if c.get("file_title") == page.get("title"):
                            c.update({k: v for k, v in meta.items() if v})
            time.sleep(1.0)

    # download
    for rec in out.values():
        for idx, c in enumerate(rec["candidates"]):
            if not c.get("thumb"):
                continue
            path = os.path.join(PHOTOS, "%s_%d.jpg" % (rec["key"], idx))
            if not os.path.exists(path):
                raw = get(c["thumb"], headers={"Accept": "image/*"}, retries=3)
                if not raw:
                    continue
                with open(path, "wb") as f:
                    f.write(raw)
            rec["photos"].append({"file": path, "file_title": c.get("file_title"), "src": c.get("src"),
                                  "artist": c.get("artist", ""), "license": c.get("license", ""),
                                  "licenseurl": c.get("licenseurl", ""), "descurl": c.get("descurl", ""),
                                  "objectname": c.get("objectname", ""), "imagedesc": c.get("imagedesc", "")})
        print("[photo] %-18s %d/%d" % (rec["key"], len(rec["photos"]), len(rec["candidates"])))

    with open(os.path.join(DATA, "spots_raw.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("DONE")


if __name__ == "__main__":
    main()
