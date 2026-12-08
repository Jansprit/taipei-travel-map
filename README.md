# 台北 3D 旅行地圖

一份可直接用瀏覽器開啟、也可嵌入網頁預覽的**單一 HTML 檔**互動式台北旅遊地圖：23 處景點、23 張真實實拍照片、3 條自動導覽路線、可切換的底圖圖層。

線上版：<https://jansprit.github.io/taipei-travel-map/>

---

## 功能

- **自繪 3D 城市模型**：以真實經緯度投影成可平移、縮放、旋轉的 3D 地圖。
- **三層圖釘**：依推薦層級分為 A 經典必訪（琥珀金）、B 深度玩法（珊瑚橘）、C 街區小品（青玉），高度與顏色雙重編碼。
- **三條自動導覽路線**：經典首訪（11 站）、文青散步（6 站）、北投山行（6 站），逐站自動飛航，當前站圖釘發光，可選 zh-TW 語音朗讀。
- **語音唸完才換站**：開啟語音朗讀後，每一站的解說會完整說完才切到下一站，不再被固定 11 秒的節拍硬生生切斷；引擎若無聲或異常則自動恢復原節奏。
- **每站完整資訊**：真實照片、主要看點、遊玩貼士、地址、捷運交通、建議停留時間、花費、最佳時段。
- **自適應版面**：桌機、平板、手機各自一套版面，行動版採 Material 3 bottom sheet 與導覽列模式。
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

## 自適應版面（桌機／行動）

版面依視窗寬度自動切換三種 window size class，沿用 Material 3 與 iOS HIG 的行動互動模式：

| 視窗 | 模式 | 版面 |
|---|---|---|
| ≥ 1024 px | expanded | 右側固定側欄（390 px）、底部路線導覽列、左下圖例 |
| 640–1023 px | medium | 側欄縮為 330 px，圖例上移讓位給導覽列 |
| < 640 px | compact | 底部抽屜（bottom sheet）＋底部導覽列 |

行動版（compact）提供：

- **底部抽屜**：三段吸附點（收起／半開／全開），可上滑展開、下滑收合，快滑直接跳段；展開時地圖會自動上移讓出空間。
- **底部導覽列**：景點／圖層／路線／導覽四個分頁，單手可達；抽屜頂端另有分頁列與搜尋框。
- **觸控手勢**：單指平移（含滑動慣性）、雙指縮放（以兩指中心為錨點）、雙擊在「全圖」與細節間切換；頁面本身的縮放與雙擊已封鎖。
- **安全區適配**：使用 `env(safe-area-inset-*)` 處理瀏海與 home 指示條；觸控裝置的點擊目標放大到 44–48 px。
- **標籤減量**：窄螢幕遠景只顯示 A 級景點標籤，拉近後恢復全部，避免重疊。

## PWA（可加入手機主畫面）

線上版附 `manifest.webmanifest` 與 `sw.js`：

- iOS：Safari「分享 → 加入主畫面」；Android Chrome：選單 →「安裝應用程式」。
- 離線可用：Service Worker 快取應用程式本體與圖示，飛航模式下仍可開啟地圖、瀏覽 23 張照片與文案（微縮模型圖層完全離線）。
- 外部底圖瓦片（Esri／Google）不快取，需連線時才會載入。



```
index.html          線上成品（單一檔，含 23 張 base64 內嵌照片，約 2.6 MB，含 PWA 標記）
台北3D旅行地圖.html   桌面版單檔成品（不注入 PWA，離線直接開啟）
manifest.webmanifest PWA 應用程式描述（名稱、圖示、捷徑）
sw.js               Service Worker：應用程式本體離線快取
icons/              PWA 圖示（192 / 512 / maskable）
scripts/
  template.html     頁面模板（3D 引擎、圖層系統、響應式介面）
  content.py        繁體中文內容：23 站的看點、tips、交通、建議時間
  build_html.py     打包腳本：合併座標、文案、照片 → index.html（線上版另注入 PWA）
  fetch_data.py     向維基百科／Wikimedia Commons 抓取座標與照片
  check_coords.py   以維基 infobox ＋ Nominatim 交叉校對座標
  sup_photos.py     為特定景點補抓候選照片
  make_sheet.py     產生候選照片接觸表，用於人工核對照片是否對應實景
  make_icons.py     產生 PWA 圖示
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
- **響應式自寫**：沒有引入任何前端框架，Material 3 / iOS HIG 的版面與手勢模式以原生 CSS 與 Pointer Events 實作，仍維持單檔、零依賴。
- **3D 引擎自製**：以 Canvas 2D 手寫相機、投影與深度排序，未使用 Three.js 等函式庫。
- **底圖透視貼圖**：把真實瓦片反投影回地面座標後逐格做紋理映射，因此圖釘能精確壓在真實地物上；瓦片會裁切對齊地圖板邊界，拉近時貼圖依然完整對位。
- **座標雙重校驗**：所有經緯度均以維基百科 infobox 與 OpenStreetMap Nominatim 交叉核對，再與實地照片比對後才採用。
