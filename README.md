# 台北 3D 旅行地圖

一份可直接用瀏覽器開啟、也可嵌入網頁預覽的**單一 HTML 檔**互動式台北旅遊地圖：23 處景點、23 張真實實拍照片、3 條自動導覽路線、可切換的底圖圖層。

線上版：<https://jansprit.github.io/taipei-travel-map/>

---

## 功能

- **自繪 3D 城市模型**：以真實經緯度投影成可平移、縮放、旋轉的 3D 地圖。
- **三層圖釘**：依推薦層級分為 A 經典必訪（琥珀金）、B 深度玩法（珊瑚橘）、C 街區小品（青玉），高度與顏色雙重編碼。
- **三條自動導覽路線**：經典首訪（11 站）、文青散步（6 站）、北投山行（6 站），逐站自動飛航，當前站圖釘發光，可選 zh-TW 語音朗讀。
- **每站完整資訊**：真實照片、主要看點、遊玩貼士、地址、捷運交通、建議停留時間、花費、最佳時段。
- **底圖圖層可切換**：微縮模型（自繪，離線可用）／街道圖（Esri）／衛星影像（Esri）／Google 街道圖與衛星圖（需自備 Maps Static API 金鑰）。
- **一鍵跳轉 Google 地圖**：每站附「在 Google 地圖開啟」與「導航到此」。
- **照片來源全部標示**：每張照片標註作者、授權條款與 Wikimedia Commons 原始檔連結。

## 圖層與授權

| 圖層 | 來源 | 說明 |
|---|---|---|
| 微縮模型 | 自繪 | 預設，離線可用 |
| 街道圖 | Esri / HERE / TomTom | 免金鑰 |
| 衛星影像 | Esri / Maxar / Earthstar Geographics | 免金鑰 |
| Google 街道圖・衛星圖 | Google | 需在圖層面板貼上自己的 Maps Static API 金鑰，僅存於本機瀏覽器 |

景點照片取自 [Wikimedia Commons](https://commons.wikimedia.org/)，授權多為 CC BY-SA 4.0 / 3.0、CC BY 4.0 與 CC0，每張照片於畫面下方逐一標示。

## 專案結構

```
index.html          成品（單一檔，含 23 張 base64 內嵌照片，約 2.5 MB）
scripts/
  template.html     頁面模板（3D 引擎、圖層系統、介面）
  content.py        繁體中文內容：23 站的看點、tips、交通、建議時間
  build_html.py     打包腳本：合併座標、文案、照片 → index.html
  fetch_data.py     向維基百科／Wikimedia Commons 抓取座標與照片
  check_coords.py   以維基 infobox ＋ Nominatim 交叉校對座標
  sup_photos.py     為特定景點補抓候選照片
  make_sheet.py     產生候選照片接觸表，用於人工核對照片是否對應實景
scripts/inspect_html.py  檢查產物結構與 JS 語法
data/               抓取結果與校對紀錄
```

## 本機重新建置

```bash
python scripts/build_html.py      # 由 content.py ＋ data/ 重新產生 index.html
node --check data/_check.js       # 檢查打包後的腳本語法
```

## 設計與取捨

- **零外部依賴**：無 CDN、無外連圖片，照片與程式全部內嵌，離線也能開啟。
- **3D 引擎自製**：以 Canvas 2D 手寫相機、投影與深度排序，未使用 Three.js 等函式庫。
- **底圖透視貼圖**：把真實瓦片反投影回地面座標後逐格做紋理映射，因此圖釘能精確壓在真實地物上；瓦片會裁切對齊地圖板邊界，拉近時貼圖依然完整對位。
- **座標雙重校驗**：所有經緯度均以維基百科 infobox 與 OpenStreetMap Nominatim 交叉核對，再與實地照片比對後才採用。
