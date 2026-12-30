# Optimization Rules

每條規則格式為：**判準（何時觸發）→ 動作（改什麼）→ 邊界（何時不做）**。

執行 Step 5 時，只允許套用本檔列出的動作。分析結果未命中任何判準時，該面向的正確產出是「未觀察到需處理事項」，不是硬湊建議。

---

## 適用範圍路由

`analyze_seo.py` 回傳的 `code_type` 與 `web_surfaces` 決定哪幾組規則生效。

| 情境 | 生效規則組 |
|---|---|
| `web_surfaces` 非空 | R1–R6（頁面層）＋ R7（爬蟲指令）＋ R10（實體一致性）＋ R11（初始 HTML）＋ R12（索引提交）＋ R13（AI 使用偏好宣告）＋ R14（Favicon）＋ R15（網址遷移與導向）＋ R16（索引範圍）＋ R17（查詢承接分工，需 GSC 數據）＋ R18（索引狀態，需 GSC）＋ R19（Core Web Vitals 與行動版）＋ R20（站內連結結構）＋ R21（Agent 探索資源）＋ R22（Agent 可存取性）＋ R23（更新範圍與頻率） |
| `code_type` ∈ {library, cli} | R8（套件登錄頁）＋ R10 |
| `git remote` 為 `github.com` | R9（GitHub repo description／topics／homepage 與 README 簡短描述），不論 `code_type` 與有無 `web_surfaces` |
| 兩者皆成立（例：Go library 內含文件站） | 全部；且兩邊的專案描述、關鍵字必須一致（R10） |
| `web_surfaces` 為空且 `code_type` ∈ {library, cli} | **明確告知使用者本專案無 web SEO surface**，僅執行 R8、R10（GitHub repo 另執行 R9）。禁止虛構頁面來套用 R1–R7 |

---

## R1 — Title

**判準**：`title` 為空／顯示寬度 > 60（CJK 與全形字元計 2、其餘計 1，`title_length`）／同一 surface 內重複／未含主要關鍵字／**與頁面內容不符**（title 的主題詞不是該頁 h1 與正文實際在講的事）。

**動作**：改寫為 `{頁面主題} | {品牌}`（ZH `{頁面主題}｜{品牌}`），品牌為專案名／站名。

```html
<!-- before -->
<title>Documentation</title>
<!-- after -->
<title>Scheduler API Reference | my-scheduler</title>
```

**邊界**：
- 既有 title 已含關鍵字且長度合宜 → 不動。「換個寫法更順」不是理由
- 品牌名放尾端，以 ` | `（ZH 用 `｜`）分隔；不帶 `{owner}/` 等帳號前綴，不加 `Docs`／`文件` 等後綴
- 作者名不進 title（首頁也不放），作者歸屬由署名列、`meta author`、JSON-LD `author` 表達；例外：品牌本身就是人名的個人網站或作者頁
- 關鍵字只出現一次。`Scheduler - Go Scheduler - Cron Scheduler` 屬堆砌，禁止
- **內容優先於關鍵字**：關鍵字只放進確實以它為主題的頁面。該頁內文沒有涵蓋的詞（即使熱度高、是 config 的主要關鍵字）不得寫進該頁 title；要用就先讓內容真的涵蓋，否則改放到涵蓋它的頁面或不用
- 驗證：title 中每個主題詞（品牌名除外）都要能在該頁的 h1 或可見正文找到相同或同義的寫法；找不到的列為缺口，不能靠改 title 硬湊

### 意圖落差（需 GSC 數據）

**判準**：SKILL.md「Search Console 盤點」的 page＋query 視圖中，某查詢同時符合：90 天曝光 ≥ 100、平均排名 ≤ 10、CTR 低於全站 CTR 的一半（或 0 點擊）；且該查詢的意圖（資訊、比較、價格、購買、導覽）與該頁 title／H1 承諾的不同。以 WebSearch 查該查詢，看第一頁的頁型與 title 慣例判斷意圖，記錄查詢日期與市場。

**動作**：

| 情況 | 處理 |
|---|---|
| 該頁內文已能回答該查詢，只是 title／H1／description 沒寫出來 | 依 R1、R2 改寫，主題詞取該頁內文實際涵蓋的寫法 |
| 該頁內文答不了該查詢 | 列「需使用者決策」：補內容讓本頁承接、指定另一頁承接（R17）、或不處理；不改 title 硬湊 |
| 改寫會犧牲該頁原本帶點擊的查詢 | 列「需使用者決策」，附兩組查詢的曝光與點擊 |

**邊界**：
- 平均排名是跨曝光的平均值，排名 ≤ 10 不代表每次都在第一頁；判斷前先看 country、device 拆分，曝光集中在非目標市場的不列
- 一次只改一頁的 title，避免多頁同時變動時無法判斷是哪一項造成變化
- 曝光持平而點擊下降，Google 流量下滑文件指出 title 或摘要可能偏弱，屬本規則範圍；曝光與點擊同時下降不屬本規則，先查索引、導向與 core update

### 問句 title

title 寫成讀者會問、該頁能回答的問句，讓結果看起來就是對方要的答案。導覽標籤（側欄、選單）與 h1 是站內定位用的主題名，維持原樣；問句只放 `<title>` 與同源的 og／twitter title、`headline`。

| 條件 | 判準 |
|---|---|
| 適用 | 文件站：首頁、版本／更新紀錄頁、404 以外的每一頁（功能、設定、行為、比較、疑難排解、參考頁皆是）。其他站型：頁面主軸是回答一個定義或原理問題，且至少一項成立：該頁 GSC 查詢含問句詞（是什麼／什麼是／如何／為什麼／怎麼／what／how／why），或以 WebSearch 查該問句時第一頁過半 title 是問句 |
| 不適用 | 首頁與品牌導覽頁（搜尋者要的是官網，不是答案）、版本／更新紀錄頁、404；非文件站的清單比較型查詢（第一頁慣例是 `Best X`、`X vs Y`） |
| 發想 | title 的任務是勾起點擊：先找出讀者看完這頁能解開的內心疑惑（遇到什麼狀況、卡在哪、擔心什麼），用讀者自己的說法問出來，不是摘要頁面主題、也不是把導覽標籤加問號；可帶出觸發情境（新版本、逾時、出錯）與品牌名；最多兩個短問句 |
| 長度 | 含品牌尾綴整條顯示寬度 ≤ 60 |
| 用詞 | 主題詞取 Step 3.2 量過熱度的寫法；ZH 用全形 `？`、EN 用 `?`；各語言自行撰寫，不互譯 |
| 內容 | 問句的答案要在該頁正文找得到；正文答不出來的問句不能放進 title |
| 呼叫方 | title 由產生器組成時（例：wiki-generate 由 `seo.json` 的 `titles` 組 title），標「交由呼叫方」，附每頁建議問句 |

| 例 | 判定 |
|---|---|
| 導覽標籤 `Web UI 介面差異比較` → `Web UI 介面有新版本？差異是什麼？｜Acme` | 適用：比較頁，讀者想知道改了什麼 |
| 導覽標籤 `Agent 人格` → `Acme 的個人化設定怎麼設置？｜Acme` | 適用：設定頁，問句用讀者的說法而非內部術語 |
| 導覽標籤 `Send 失敗與 fallback` → `模型呼叫逾時，錯誤時 Acme 怎麼處理？｜Acme` | 適用：行為頁，問句帶出觸發情境 |
| `What Is an AI Agent? \| Acme` | 適用：定義頁，第一頁幾乎都是 `What Is an AI Agent?` |
| `Agent 人格？｜Acme` | 禁止：只把導覽標籤加問號，沒有依內容發想 |
| `Acme｜本地 AI Agent` 改成 `Acme 是什麼？` | 不適用：品牌首頁 |
| `你知道 Acme 能幫你省下多少時間嗎？` | 禁止：誘餌問句，正文答不出來 |

**依據與觀察：** CTR 研究結論不一致（Top4 約 500 萬筆：含問句的 title CTR 高約 14.1%；Backlinko 約 400 萬筆：16.3% vs 15.5%，不顯著），兩者皆為相關性。文件站全面改問句是使用者 2026-12-01 的決定：導覽標籤服務站內瀏覽，title 服務搜尋結果，兩者分開；套用後依 SKILL.md 觀察期（≥ 28 天）以 GSC 比較改版前後 CTR 與問句查詢曝光並回報。

---

## R2 — Meta description

**判準**：缺失／顯示寬度 > 160（CJK 與全形字元計 2、其餘計 1，`description_length`）／整站同一句／與 title 完全重複／**描述了頁面上沒有的內容**（承諾的功能、資訊或答案，點進來找不到）。

**動作**：寫一句描述該頁**實際內容**的句子，含主要關鍵字，說明使用者點進來會得到什麼。

**邊界**：
- description 不是排序因子，作用是點閱率與 AI 摘要素材。禁止塞關鍵字
- description 的每個陳述都要能在該頁可見內容找到對應；寫的是「點進來會得到什麼」，不是「希望被搜到什麼」
- 已存在且準確描述該頁 → 不動
- 大量頁面缺 description 時，**不得**用樣板批次填同一句；改為由該頁 h1 + 首段生成各自的句子，做不到就只處理主要頁面並在報告說明未處理範圍

---

## R3 — Canonical / robots meta / lang

| 判準 | 動作 |
|---|---|
| 無 `<link rel="canonical">` | 加上該頁的絕對 URL（須確認正式網域，不得猜） |
| canonical 指向不存在或非本頁的 URL | 修正 |
| `<html>` 缺 `lang` | 依內容實際語言補上（`zh-Hant-TW` / `en`） |
| `robots` meta 為 `noindex` 但該頁應被索引 | 移除；**移除前必須向使用者確認**該頁確實應公開 |
| 無 `robots` meta | 不動——預設即為可索引，補 `index, follow` 是冗餘 |
| 主要內容頁帶 `nosnippet`、過小的 `max-snippet`，或 `data_nosnippet > 0` 包住主要內容 | 向使用者確認是否有意；這些指令同時移除一般搜尋摘要與 AI Overviews / AI Mode 的輸入資格（A5） |
| 有多語版本但缺 `hreflang` | 每個語言版本列出全部語言（含自身）的 `<link rel="alternate" hreflang>`，並加 `x-default` |
| `hreflang` 不互相對應（A 指向 B，B 未指回 A）或值非合法語言碼 | 修正為雙向且使用 `en` / `zh-Hant` 等 BCP 47 語言碼 |
| 依 `Accept-Language`／IP 自動導向或在同一 URL 動態切換語言 | 改為各語言固定 URL，根路徑回傳固定內容並放可見的語言切換連結；Googlebot 通常自美國抓取且不帶 `Accept-Language`，動態切換的變體可能抓不到（A8 多語站語言判定） |

**邊界**：
- `hreflang` 各語言等權（見 SKILL.md 固定預設），`x-default` 指向語言選擇頁或無語言偏向的入口，不指向任一特定語言
- 正式網域無法從 `git_remote`、`robots.txt` 的 `Sitemap:` 指令、既有 canonical 或 `wrangler.toml` 推得時，**問使用者**，不得填 `https://example.com`。

---

## R4 — Open Graph / Twitter Card

**判準**：缺 `og:title` / `og:description` / `og:image` / `og:url` 任一。

**動作**：補齊四項；`og:type` 依頁面性質（`website` / `article`）；`twitter:card` 用 `summary_large_image` 並確認圖片實際存在於 repo 或可解析的 URL。

**邊界**：
- `og:image` 找不到實際圖檔 → 不得填造出來的路徑。改為在報告列為「需提供 OG 圖」的待辦
- OG 不影響搜尋排序，作用在社群分享與部分 AI 介面的預覽卡
- `og:image` 同時是 Google 預覽圖的訊號之一（A11）：選與頁面相關的代表圖，避開通用圖、含字圖與極端長寬比

---

## R5 — 標題階層與內容結構

**判準**：頁面 h1 數量 ≠ 1／h1 與 title 語意脫節／缺乏 h2 分段（`h2_count == 0` 且 `word_count > 600`）／主要內容與導覽在標記上無法區分。

**動作**：
- 每頁一個 h1，對應該頁主題
- 用語意化標籤標出主要內容（`<main>`、`<article>`）與導覽（`<nav>`）
- 長頁以 h2 分段，標題寫成使用者實際會問的形式（「如何設定 cron 排程」優於「設定」）
- 主要內容預設可見，不藏在折疊區或 tab；頁面載入時不以 JavaScript 控制捲動位置，呼叫 history API 或改 `location.hash` 時保留 URL 的 hash fragment（snippet「Read more」深層連結條件，A4）

**邊界**：
- **禁止**為了 AI 而把每個 section 前面塞「直答塊」樣板，或把長頁拆成大量單一問答頁——見 knowledge_anchors A4，這是被官方點名的反模式
- 既有結構已清楚 → 不動

---

## R6 — 結構化資料（JSON-LD）

**判準**：頁面內容**確實符合**某個 schema.org 類型的語意，且該類型尚未標註；或既有 JSON-LD 解析失敗（`jsonld_invalid > 0`）。

**動作**：加入對應 JSON-LD。類型對照：

| 頁面性質 | 類型 |
|---|---|
| 軟體專案首頁 | `SoftwareApplication` 或 `SoftwareSourceCode` |
| 技術文件 / 教學 | `TechArticle` |
| 部落格文章 | `Article` / `BlogPosting` |
| 站台整體 | `WebSite`＋`Organization`（放首頁） |
| 有實體營業地點 | `LocalBusiness` 子類型＋`address`＋`geo`＋`openingHours` |

**邊界（重要）**：
- 不新增 `FAQPage`、`HowTo`：Google 已不顯示兩者的 rich result（A2），也沒有專供生成式 AI 的 schema（A1、A2），新增沒有搜尋或 AI 收益；既有標註與可見內容一致者保留，不列為移除項
- 標註內容必須與頁面上**可見內容一致**。頁面沒有 FAQ 區塊就標 `FAQPage`、沒有評分就標 `aggregateRating`，屬結構化資料垃圾，會被處分
- **不得**以「提升 AI 引用」為理由加 schema——官方已否定該因果（A2）。理由寫「rich results 資格」或「實體理解」
- `SoftwareApplication` 的 rich result 須有 `offers.price`（免費填 `0`）與真實的 `aggregateRating` 或 `review`（A2）；沒有真實評分／評論者仍可標註，理由寫「實體理解」，不得補評分求資格
- 既有標註正確 → 不動

**必填屬性**：`analyze_seo.py`／`crawl_site.py` 的 `jsonld_missing` 依 `{skill_dir}/references/jsons/schema_required.json`（Google 各 rich result 文件的 Required properties）列出缺漏；`jsonld_no_rich_result` 為 Google 已不顯示 rich result 的類型（FAQPage、HowTo）。

| 判準 | 動作 |
|---|---|
| `jsonld_missing` 非空，缺的值頁面上可見 | 補上該屬性，值取自頁面可見內容 |
| 缺的值頁面上沒有（例：`aggregateRating`） | 不補；規劃註明「不具 rich result 資格，保留標註供實體理解」 |
| `jsonld_no_rich_result` 非空 | 標註與可見內容一致者保留，規劃不得寫「rich result 資格」當理由 |
| `BreadcrumbList`：頁面有可見麵包屑但未標註 | 依可見麵包屑補 `BreadcrumbList`（`position`、`name`，最後一項可省 `item`）|
| 文件站／多層目錄站（`depth_distribution` 有 ≥ 2 層）沒有可見麵包屑 | 列為 Medium：範本加可見麵包屑導覽（`<nav aria-label="breadcrumb">`）並同步輸出 `BreadcrumbList`；有建置流程者改範本 |

- Phase A 查到 Google 某類型的必填屬性變動或停止顯示 → 就地更新 `schema_required.json`（含 `verified` 日期）
- 子類型（`Restaurant` 等 LocalBusiness 子類型）不在清單時依父類型人工比對，不另造規則
- 麵包屑只反映實際的站台階層；扁平站（全部頁面距首頁 1 層）不加

**Organization 判準**：只為**實際存在**的組織產生 `Organization` 節點——公司登記名稱、有官網或 GitHub org 可對應者。地區、職能、口號等定位文字（例：「City · Software Engineering」）不是組織，放可見署名或 tagline，不得成為 `Organization` 並把作者掛為 `founder`。多語站各語言頁用該語言的正式名稱（例：中文頁用中文登記名、英文頁用英文登記名），另一語言放 `alternateName`，`@id` 共用（顯示位置的主輔順序見 R10「多語名稱」）。作者網站已宣告 Organization 時沿用其 `@id`。（歷史事故：曾有文件站把定位文字宣告為組織，作者網站上沒有對應節點。）

**日期（A10）**：`Article` / `BlogPosting` / `TechArticle` 須帶 `datePublished`，內容曾更新者帶 `dateModified`（`jsonld_date_modified == false` 即觸發），值取自 git 修改時間或**內容雜湊有變動時**的建置日期，並在頁面上可見顯示同一日期。有建置流程者由建置階段寫入：保存每頁內容雜湊與 `published`／`modified`，雜湊改變才更新 `modified`；雜湊只涵蓋該頁可見正文（頁面原文），不含 title／description／keywords／canonical／hreflang／JSON-LD，只改這些不更新 `modified`（Google *Attribution and factuality in Search generative AI features* 2026-11-24：內容未實質變動不改頁面日期；使用者 2026-11-30 改定，取代 2026-10-21「meta 變動也更新日期」）；sitemap `lastmod` 取同一值。**不得**直接用檔案 mtime 或每次建置的日期——重新產生檔案就會變動，等同內容未變卻更新日期。**禁止**內容未變動時更新日期。

---

## R7 — 爬蟲指令

### R7.1 robots.txt

| 判準 | 動作 | 嚴重度 |
|---|---|---|
| `User-agent: *` + `Disallow: /`（站台應公開） | 移除全站封鎖 | Critical |
| 封鎖了檢索型 bot（`OAI-SearchBot`／`Claude-SearchBot`／`PerplexityBot`／`Googlebot` 等） | 向使用者確認是否有意；非有意則移除 | Critical |
| 無 robots.txt | 建立，含 `Sitemap:` 指令 | Medium |
| 有 robots.txt 但無 `Sitemap:` 指令且 sitemap 存在 | 補指令 | Low |
| 使用者明確表示要退出 AI 訓練 | 逐一列出訓練型 bot（見 A5 表），**不得**用 `*` | — |
| robots.txt 封鎖使用者觸發型 fetcher（`Google-Agent`、`ChatGPT-User`、`Perplexity-User`） | 告知該規則無效（這些 fetcher 忽略 robots.txt，見 A5）；實際需要阻擋者改在 CDN / WAF 層處理 | Low |
| 站台在 CDN／WAF 開 blanket bot protection（對所有自動化請求套 challenge／CAPTCHA 的規則），且未豁免 verified bots | 列入「需人工後續」：開啟「允許 verified bots」或改為只針對特定 bot 的規則；需暫時降速時短期回 429／503，不長期使用，且降速規則排除 `/robots.txt`（robots.txt 回 429／5xx 時 Google 停爬全站，無快取版本時持續停爬；A5，Search Central Blog 2026-11-11、robots-txt-spec 2026-12-02）。repo 看不出 CDN／WAF 設定時列為詢問項，不以偽造 `Googlebot` UA 的請求判斷（verified bot 以 IP 辨識，偽造 UA 必被 challenge） | High |
| 使用者要讓 Google 代管 agent 操作網站，但 CDN／WAF 有資料中心 ASN 封鎖、「AI agent」類別封鎖、互動式 CAPTCHA／JS challenge 或 per-IP rate limit 會攔到 `Google-Agent` | 列入「需人工後續」：以 `User-Agent` 含 `Google-Agent`＋IP 在 `user-triggered-agents.json`（有簽章時再驗 Web Bot Auth）辨識，已驗證者跳過 challenge；允許規則優先於上述封鎖、涵蓋站內搜尋／表單／XHR／`api.*` 等操作路徑、rate limit 豁免已驗證 IP 段、proxy 保留原始 IP 與簽章 header（A5，allow-google-agent 2026-11-17）。是否允許 agent 操作由使用者決定，未表態時列為詢問項，不預設放行 | Medium |
| 使用者想退出 AI Overviews 而封鎖 `Google-Extended` | 告知 `Google-Extended` 不影響 AI Overviews / AI Mode；可退出的途徑是 Search Console「Search generative AI」property 層級開關（使用者手動設定，列入「需人工後續」）或 `nosnippet` 系列（同時移除一般摘要），說明兩者代價（A5） | — |
| 新產生的 robots.txt 規則路徑含非 ASCII 字元 | 以 percent-encoded 形式書寫（`/foo/%E3%83%84`）；Google 兩者等價，編碼後第三方工具較易處理（A5，robots-txt-spec 2026-10-23） | — |

### R7.2 sitemap.xml

**判準**：無 sitemap；或 sitemap 存在但頁面數與 `page_count` 明顯不符。

**動作**：產生／更新 sitemap，含 `<lastmod>`。有建置流程者改為在建置階段產生，不手動維護一份會漂移的靜態檔。

**邊界**：sitemap 內的 URL 必須是實際可存取的正式網域路徑；推不出網域就先問。

### R7.3 llms.txt

**判準**：`web_surfaces` 非空即產生，不論是否為 agent-facing 文件（使用者 2026-10-21 指定：SEO／GEO／AEO 面向全部補齊）。

**動作**：於文件站根目錄產生 llms.txt，列出主要文件頁的標題、URL 與一行說明，並依 llms.txt 規格**最新版**（A3、A12）實作其探索機制。研究查到規格新版時，新增的機制一律列入規劃實作，不列為「選用、由使用者決定」。目前（v2.1）包含：

| 項目 | 內容 |
|---|---|
| 每頁 Markdown 版 | `/{slug}.md`（目錄型 URL 用 `index.md`）；llms.txt 的連結指向 Markdown 版 |
| 探索連結 | 每頁 `<head>` 加 `<link rel="alternate" type="text/markdown" href="...md">` 與 `<link rel="describedby" href="/llms.txt">` |
| 可見連結 | 頁面可見區（如署名列）放 `llms.txt` 與本頁 Markdown 連結——fetch 工具把 HTML 轉成 Markdown 後連結仍在，不跟隨 `<head>` link 的 agent 也找得到 |
| 段落格式 | H1 站名＋blockquote 摘要；每個 H2 段名描述該段內容（不用 `## Optional`，v2.1 已移除此慣例），段首可放一句摘要再列連結；連結寫相對路徑時在 blockquote 後加獨立一行 `Base URL: https://{host}/{涵蓋路徑}/`，未寫 `Base URL:` 時一律用絕對 URL |
| 符號索引 | 函式庫／SDK 文件在 llms.txt 加 `## Symbols`：公開符號 → 記載它的頁面，讓以符號名查文件一次命中 |
| 全文檔 | `llms-full.txt` 依導覽順序串接全部頁面、每段標示來源 URL；多語站每個語言各一份 |
| 編碼 | `.md`、`.txt` 回應的 `Content-Type` 必須帶 `charset=utf-8`（靜態託管常預設不帶，瀏覽器以 Latin-1 解碼，CJK 全成亂碼）；部署後以 `curl -sI` 確認 |

**產生方式（依專案有無建置流程二選一，必須向使用者說明取捨）**：

| 專案型態 | 做法 | 代價 |
|---|---|---|
| 有建置流程（頁面清單由某個 NAV / manifest / frontmatter 驅動） | 在建置階段由該來源產生 | 需改建置腳本；文件增刪自動同步 |
| 無建置流程，或使用者明確表示不動程式 | 直接寫靜態檔 | 不碰程式；**文件增刪時會漂移**，須在報告標明此風險 |

**產出後必須驗證（強制）**：把 llms.txt 內的每個 URL 對照實際頁面（Markdown 版）清單比對，列出「llms.txt 有但頁面無」與「頁面有但 llms.txt 無」兩份差集。llms.txt 是給 agent 讀的入口索引，指向 404 比沒有這個檔更糟——agent 會把它當成權威清單。

**邊界**：
- 任何情況下**不得**宣稱 llms.txt 會提升搜尋或 AI 可見度
- **不得因為「它不影響排名」就在規劃中略過本規則**：`analyze_seo.py` 的 `crawler_directives.llms_txt` 已回報其有無，判準成立時它就是一個待執行項，不是可選的加分題。（歷史事故：曾有一次執行中，llms.txt 因被歸類為「非文字改動」而在套用階段被整項跳過，使用者事後才發現漏掉。）

---

## R8 — 套件登錄頁 metadata（library / cli）

函式庫與 CLI 的「搜尋結果頁」是套件登錄站，不是自家網站。

| 生態 | 可優化欄位 | 判準 |
|---|---|---|
| npm | `description`、`keywords`、`homepage`、`repository` | `description` 為空或未含主要關鍵字；`keywords` 為空 |
| PyPI | `description`、`keywords`、`classifiers`、`project_urls` | 同上 |
| Packagist | `description`、`keywords`、`homepage` | 同上 |
| pkg.go.dev | 套件層 doc comment（`// Package xxx ...`）、README | package 註解缺失或未說明用途；同名套件存在時，註解首句須寫出能區分的用途與作者／組織脈絡 |

**動作**：description 一句話寫清楚「這是什麼 + 解決什麼」；keywords 取 3–8 個使用者實際會搜的詞。

**邊界**：keywords 上限 8 個，塞滿無關詞在多數登錄站會降低相關性評分。Go 沒有 keywords 欄位——**不得**虛構。

---

## R9 — GitHub repo 與 README

GitHub repo 頁是與網站並列的搜尋面（「X alternative」類查詢結果以 GitHub repo 為主），與網站一起依同一組定位優化，不另立方向。

**判準**：`gh repo view {owner}/{repo} --json description,repositoryTopics,homepageUrl` 的實際值有任一不成立：

| 欄位 | 通過條件 |
|---|---|
| description | 等於 config `one_liner.en`（保留既有類型前綴，如 `(module)`） |
| topics | 涵蓋主要關鍵字對應的 GitHub topic（小寫連字號，如 `self-hosted`），GitHub 上限 20 個；每個 topic 的使用 repo 數 ≥ 1,000 |
| homepage | 等於 config `domain`（有網站時） |
| README 簡短描述 | README h1 下方第一個 blockquote，EN／ZH 分別等於 `one_liner.en`／`one_liner.zh` |

**定位句 `one_liner`**：description、README 簡短描述與 topics 的單一來源，寫入 config。

| 欄位 | 條件 |
|---|---|
| `one_liner.en` | 固定格式 `A [tech] [what it is] with [f1], [f2], and [f3]`，≤ 20 個英文單字，句尾無句號；含 config 主要關鍵字至少一個；與網站首頁 description 同一定位 |
| `one_liner.zh` | 同結構以中文撰寫（約 20–26 字），含 ZH 主要關鍵字至少一個，非逐字翻譯 |
| topics | 由同一組主要／次要關鍵字推導；候選取自 research digest「競品研究」中高星同類 repo 的 topics |

config 已有 `one_liner` 且仍符合條件 → 沿用；不符或缺 → 重新設計，於 Step 4 規劃中列出「現況 → 新值」由使用者確認。

**動作**：
- description／topics／homepage 不通過 → 組出單一 `gh repo edit` 指令（`--description`、`--add-topic`、`--homepage`；要移除已偏離定位的 topic 才加 `--remove-topic`），以 `AskUserQuestion` 附完整指令與「現況 → 新值」對照詢問是否更新
- 使用者同意 → 直接執行，再跑一次 `gh repo view` 確認三個欄位已生效；否決 → 指令列入「需人工後續」
- README 簡短描述不等於 `one_liner` → 只替換 `README.md` 與中文 README（`README.zh.md` 或 `doc/README.zh.md`）的簡短描述那一行 blockquote，其餘內容不動

**邊界**：
- README 由產生器管理時，簡短描述列「交由呼叫方」並附 `one_liner`，不直接改；結構與其他段落的建議只回報，交由產生器重生成
- `gh repo edit` 改的是公開的遠端狀態：未經該次 `AskUserQuestion` 同意不得執行；同意只涵蓋問題中列出的那一條指令
- 每個候選 topic 先以 `gh api "search/repositories?q=topic:{topic}&per_page=1" -q .total_count` 查使用 repo 數（逐一查詢間隔 2 秒，避開 search API 每分鐘 30 次限制）：< 1,000 不加；同義詞擇使用數最多的一個（`self-hosted` 40k 優於 `selfhosted` 2k）。詢問時預覽列出每個 topic 的使用數；既有 topic 低於門檻者列為移除候選一併詢問，不自行移除
- topic 的社群語意要與專案相符，不只看字面：查該 topic 頁前幾名 repo 的性質，不同就不加
- topics 不塞與專案無關的熱門詞；description 不堆疊同義詞（禁止動作：關鍵字堆砌）

---

## R10 — 實體一致性

**判準**：專案名／產品名／作者名在下列位置出現不一致寫法。

檢查位置：`package.json` name、`go.mod` module、README h1、網站 `<title>` 品牌段、`og:site_name`、JSON-LD 的 `name`、GitHub repo 名。

**動作**：統一為單一正式寫法，其餘位置對齊。

**Person／Organization 節點的 `sameAs`**：Person `sameAs` 以 `{skill_dir}/.doc/author.json` 的 `same_as` 為必含清單（不存在時以 `AskUserQuestion` 詢問 `author_name`、`author_url`、`same_as` 一次並寫入）（使用者 2026-10-02 指定），每個站台全數放入、不得刪減，作者網站本身也在內；再與作者網站同一 `@id` 節點比對，差異列入人工後續。個人帳號放 Person、組織帳號（GitHub org）放 Organization，不混放。站外網站（作者個人網站、LinkedIn）的對應修改列入「需人工後續」。

**為何**：實體一致是 Tier 2 研究中少數反覆被證實有效的做法（A8）；名稱漂移會讓引擎無法把散落的提及歸戶到同一實體。

**出處與作者資訊**：`web_surfaces` 非空，且內容頁沒有可見的作者署名、站台沒有 About 頁或作者頁（可連到 `{skill_dir}/.doc/author.json` 的 `author_url` 也算）→ Medium：範本加可見署名並連到 About／作者頁；About 頁內容（誰維護、背景、聯絡方式）由使用者提供，列「需人工後續」，不得代寫經歷。依據：Google *Attribution and factuality in Search generative AI features*（2026-11-24）把清楚的出處與作者／站台背景（作者頁、About 頁）列為 AI 功能歸屬的建議做法，重要資訊須以文字呈現。

**多語名稱**：人名、組織名、產品名有兩種語言寫法時，每個語言版本以**該頁語言的名稱為主、另一語言為輔**，兩個語言版本的順序相反：

| 位置 | 英文、韓文頁 | 中文、日文頁 |
|---|---|---|
| 顯示用（`<title>` 名稱段、`og:title`／`twitter:title`、H1、WebPage `name`、`meta author`、頭像 `alt`、404 頁） | `Jane Doe (王小明)` | `王小明 (Jane Doe)` |
| JSON-LD Person／Organization `name` | 只寫該頁語言名稱（`Jane Doe`；韓文頁沒有韓文名時用英文名） | 只寫該頁語言名稱（`王小明`） |
| JSON-LD `alternateName` | 放另一語言名稱與其他寫法（`王小明`、帳號名） | 放另一語言名稱與其他寫法（`Jane Doe`、帳號名） |

- 輔助名稱寫在半形括號內、前面空一格；不用 `王小明 Jane Doe` 這類無分隔並列
- 只有單一語言寫法的名稱（品牌只有英文名）各語言頁都用同一寫法，不硬翻譯
- 同一頁所有顯示位置用同一種順序；README（`README.md`／`README.zh.md`）由產生器管理時列入「交由呼叫方」
- `alternateName` 必須保留另一語言名稱：兩個語言的寫法靠它歸為同一實體，拿掉後跨語言查詢會被視為兩個人或兩家公司

**為何**：使用者 2026-11-12 指定。各語言頁的讀者與查詢以該語言名稱為主，主名稱放前面才符合該語言的搜尋與閱讀習慣；另一語言放輔助位置，讓跨語言查詢仍能確認是同一實體。

**邊界**：
- 大小寫與連字號差異（`my-scheduler` vs `My Scheduler`）若分屬「套件識別碼」與「展示名稱」兩種用途，屬合理差異，不強制統一；真正要抓的是三種以上互不對應的寫法
- 站外品牌提及（YouTube、Reddit、第三方評測）與 AI 可見度高度相關（A8），但無法由修改檔案達成，只列入「需人工後續」；只建議真實的曝光管道（發表、投稿、回答社群問題），不建議購買或自行散布提及——Google 明列追求不真實的站外提及沒有幫助（A1）

---

## R11 — 主要內容存在於初始 HTML

**判準**：任一頁 `csr_shell == true`（空的 `#root` / `#app` / `#__next` 掛載點且字數 < 50）；或 `web_framework` 為 `vite` 等純 CSR 建置且 index 頁字數極低。

**動作**：改為 SSR、SSG 或建置期 prerender，讓標題、正文、主要表格在未執行 JavaScript 時即存在於 HTML。以 `curl -s {url} | grep` 或停用 JavaScript 瀏覽確認。

**嚴重度**：Critical。OAI-SearchBot 不執行 JavaScript（A6），固定預設的目標引擎含 ChatGPT，內容抓不到時其餘規則皆無意義。

**邊界**：
- 改渲染模式屬架構變更，規劃中只列方案與影響範圍，**須使用者確認後才動**
- 只有互動元件（表單、圖表）由 JS 渲染而正文已在 HTML → 不觸發
- 不得以 user-agent 判斷對 bot 回傳不同內容——屬 cloaking（禁止動作）

---

## R12 — 索引提交與量測（Google + Bing）

**判準**：`web_surfaces` 非空，且下列任一不成立：

| 檢查 | 依據欄位 |
|---|---|
| Google Search Console 已驗證 | `pages[].site_verification` 含 `google`，或使用者確認已用 DNS 驗證 |
| Bing Webmaster Tools 已驗證 | `site_verification` 含 `bing`，或使用者確認已驗證 |
| sitemap 已存在且可提交 | `crawler_directives.sitemap_files` / `robots_txt_sitemaps` |
| 內容更新會主動通知 Bing | `metadata_apis.indexnow` |
| GSC「Search generative AI」設定為 Include（預設）或 Inherit，未被排除 | 使用者確認（設定只在 Search Console 後台，API 讀不到）；Exclude 時 AI Overviews／AI Mode 不會引用本站（A5） |

**動作**：
- 未驗證 → 列入「需人工後續」：於 GSC 與 BWT 驗證並提交 sitemap；BWT 可直接匯入 GSC 設定
- 「Search generative AI」為 Exclude 且使用者沒有退出 AI 功能的意圖 → 列入「需人工後續」：於 Settings > Search generative AI 改回 Include；是否退出由使用者決定，不預設改回
- 有建置／部署流程且未接 IndexNow → 規劃在部署後送出變更 URL 至 IndexNow（需使用者提供或同意產生 key，key 檔置於站台根目錄）。實作要求：key 檔在部署**前**產生並隨站台上線；每次只送 `lastmod` 與上次送出紀錄不同的 URL，不重送未變更頁面；回應 200／202 才記錄為已送出，其他狀態碼視為失敗並輸出回應內容（讀取上限 8 KiB）
- 量測指向一手報告：GSC 的 Generative AI performance report、BWT 的 AI Performance（Copilot、Bing AI 摘要與 select partner integrations；官方未點名 ChatGPT），以其 Citation Share／Intents／Topics（2026-06 preview，A9）判讀各 grounding query 的引用佔比；Topics Portfolio（2026-10-13 beta，A9）的 Opportunity Queries 只作規劃方向參考，官方標明非精確數據

**為何**：ChatGPT 與 Copilot 的檢索層是 Bing 索引（A9），只做 Google 等於放棄這兩個引擎。

**邊界**：
- 驗證碼由使用者從各自後台取得，**不得**填造 `content` 值
- 無部署流程者不為 IndexNow 新建 CI——列為建議，交由使用者決定
- 不引用第三方工具的「AI 可見度分數」作為成效依據（A1）

## R13 — AI 使用偏好宣告

**判準**：`web_surfaces` 非空，且 knowledge_anchors A12 中「可實作」欄為「是」或「需使用者決定政策」的機制尚未宣告；或已宣告的語法與 A12 最新狀態不符。

**動作**：
- 第一次執行時詢問使用者政策：是否允許 AI 訓練（`train-ai`／`ai-train`）、AI 即時輸入（`ai-input`／`ai-use`）、搜尋（`search`），寫入 config（`ai_usage`）；之後依 config 套用，不再詢問
- 依 A12 當下可實作的機制同時輸出，並存不衝突：
  - IETF aipref：只用 HTTP header `Content-Usage: train-ai=y|n, ai-use=y|n, search=y|n`（靜態站用 `_headers` 的 `/*` 規則，worker 在回應加 header）；**不寫進 robots.txt**。為何：Lighthouse「robots.txt 無效」稽核把 `Content-Usage` 判為 `Unknown directive`，整份 robots.txt 被標為格式錯誤（2026-12 實測；同檔的 `Content-Signal` 不報錯）
  - 共用訓練偏好 policy token：robots.txt 獨立 group `User-Agent: __usage_ai-training`，`train-ai=n` 寫 `Disallow: /`、`train-ai=y` 寫 `Allow: /`；不併入 `User-agent: *` group（`*` 不匹配此 token）
  - Cloudflare Content Signals：robots.txt `Content-signal: search=yes|no, ai-input=yes|no, ai-train=yes|no`
  - TDMRep：僅在使用者要表達 EU DSM 第 4 條保留時輸出 `/.well-known/tdmrep.json`
- 有建置流程者由建置產生，不手寫靜態檔

**邊界**：
- 政策值是內容授權決策，**不得**由 agent 代填預設值
- aipref 仍為 draft（A12），語法以 A-5 最新抓取為準；狀態變動時依 research_protocol A-5 判讀規則修正
- 不得宣稱這些宣告會提升排名或 AI 引用；它們只表達使用偏好。`__usage_ai-training` 已有 Google、Bing、OpenAI、Anthropic 宣告支援但尚未生效（A12）；其餘機制主要廠商截至 A12 驗證日皆未宣告支援
- 詢問 `train-ai` 時一併說明：Google 將 `__usage_ai-training` 的 disallow 視同 disallow `Google-Extended`，同時退出 Gemini Apps grounding（A5）；退出訓練但保留 Gemini Apps grounding 無法以此 token 或 `Google-Extended` 達成
- robots.txt 已有明列訓練型 bot 的 group（`Google-Extended`、`ClaudeBot` 等）且規則與 `train-ai` 值矛盾時，列出矛盾並請使用者決定改哪一邊：Google 與 Anthropic 皆以明列的 bot 規則優先於 `__usage_ai-training`，矛盾時共用 token 對該 bot 無效（A5，Anthropic 8896518 2026-11-04；Search Central Blog 2026-10-30）
- Bing 頁面層 `ai-training`／`ai-grounding`（meta `Bingbot`、`X-Robots-Tag: Bingbot:`）只在使用者明確要對 Bing 做頁面層控制時輸出；`ai-grounding:disallow*` 會降低 Copilot 等 AI 體驗曝光，值須使用者決定（A12）
- robots.txt 只放 RFC 9309 指令、`Sitemap`、`Content-Signal` 與 `__usage_ai-training` group；其他新提案指令先確認 Lighthouse robots.txt 稽核不報 `Unknown directive` 再放，否則改用 HTTP header 或 well-known 檔
- 只追蹤不實作 A12 中「可實作＝否」或「網站端無需動作」的項目（Web Bot Auth、MCP Server Card、WebMCP、未獲廠商宣告支援的個人 draft）

---

## R14 — Favicon

**判準**：`web_surfaces` 非空，且頁面無 `<link rel="icon">`、`/favicon.ico` 亦不存在；或 favicon 非 1:1、小於 48x48，或僅提供 SVG。

**動作**：以作者／專案既有的 1:1 圖（先 `curl -sIL` 驗證 200 且為 image/*）轉成 PNG（建議 48 的倍數，如 192x192）放站台根目錄，每頁 `<head>` 加 `<link rel="icon" href="/favicon.png">`；有建置流程者由建置模板輸出。

**為何**：AI Overviews／AI Mode 的來源卡片與連結輪播顯示站名與 favicon（Google *Attribution and factuality in Search generative AI features* 2026-11-24），缺 favicon 時引用連結的辨識度較低；一般搜尋結果同樣顯示。

**依據**：knowledge_anchors A2 favicon 支援格式（`developers.google.com/search/docs/appearance/favicon-in-search`，Last updated 2026-08-28：BMP、GIF、ICO、PNG、JPEG、PPM、TIFF，未列 SVG；1:1、至少 8x8，建議大於 48x48；每個 hostname 一個）。使用者 2026-10-03 指定納入規則。

**邊界**：
- 找不到可驗證的 1:1 圖 → 不得填造路徑，列為「需提供 favicon」待辦
- favicon 影響搜尋結果的站台圖示顯示，不是排序訊號，不得宣稱提升排名
- 子路徑站台（同 hostname 下多站）共用同一 favicon，不在子路徑另設

---

## R15 — 網址遷移與導向

**判準**（來源：`crawl_site.py` 的 `probes`、`legacy`）：

| 判準 | 嚴重度 |
|---|---|
| 不存在的路徑回 3xx（`probes.missing_page`），尤其導回首頁 | High |
| 不存在的路徑回 404，但頁面只有平台預設錯誤頁、沒有專案介紹與導覽 | Medium |
| 舊網址（git 歷史推出）回 302／307，或導回首頁（`to_root`） | High |
| 舊網址回 404，但現行站有語意對應的頁面 | Medium |
| `http://`、結尾斜線、`.html`、`index.html` 變體回 307／302 或多跳 | Low |

**動作**（每一項都列為「需使用者決策」，以 `AskUserQuestion` 逐網址確認後才套用）：
- 不存在的路徑回 404 頁（狀態碼 404）：頁面含專案介紹（一兩句定位）、首頁連結與文件導覽，`<meta name="robots" content="noindex">`；不兜底導向首頁
- 一頁拆成多頁：原網址以單一 301 導到其中一頁（承接原主題主體的那頁）
- 改名或併入其他頁：舊網址以單一 301 導到語意最接近的現行頁；整理成一張對照表放在部署設定（worker、`_redirects`、伺服器設定或其讀取的對照檔），由建置或部署讀取
- 已移除且沒有對應頁的網址：回 404 頁，不導回首頁
- 網址變體統一 301 到 canonical 形式

**為何**：Google 把「導回首頁」與「302 兜底」視為 soft 404，舊網址累積的訊號不會轉移；302／307 是暫時導向，Google 會繼續索引來源網址。

**邊界**：
- 對照表的對應關係須以頁面內容查證；拆分要導向哪一頁、哪些網址移除改回 404，一律由使用者決定，不自行套用（使用者 2026-10-23 指定）
- 不為了消除 404 而把網址導到不相干的頁面；沒有對應頁就讓它回 404 頁
- 導向由共用範本產生時，修範本而非逐站修補，並在規劃註明範本路徑
- Cloudflare 等平台自動加上的變體導向無法改碼時，列為 Low 並說明平台限制

---

## R16 — 索引範圍

**判準**：`crawl_site.py` 的 `composition` 中，單一非主要內容前綴（版本頁 `/released/*`、展示頁、標籤頁、分頁）占 sitemap URL ≥ 30%；或同一模板產生大量內容極少的頁面（`word_count` 低於站內中位數的 1/3）；或站台讓使用者產生供直接分享、協作或工具用途的頁面（分享連結頁、生成結果頁、互動工具輸出頁）且可被索引或列入 sitemap。

**動作**：列為「需使用者決策」，選項如下：

| 選項 | 做法 |
|---|---|
| 整組 noindex（版本頁預設） | 該前綴全部頁面（版本頁含 `/released/` 聚合頁）加 `<meta name="robots" content="noindex, follow">` 與 `X-Robots-Tag: noindex, follow`，並移出 sitemap；不用 robots.txt `Disallow`（擋爬後 Google 讀不到 noindex，網址可能只憑外部連結留在索引） |
| 保留索引頁、單頁 noindex | 保留聚合頁可索引，個別頁加 `noindex, follow` 並移出 sitemap（版本頁以外的前綴，如標籤頁、分頁） |
| 只移出 sitemap | 頁面仍可被連結發現，但不主動提交 |
| 維持現狀 | 該類頁面確實有人搜（例：版本號查詢承接得到），記錄理由 |

**為何**：sitemap 是提交「希望被索引的頁面」，大量低價值頁面會稀釋爬取資源與站點品質訊號（Google build-sitemap 文件：只放想出現在搜尋結果的正式網址）。使用者產生的分享／生成／工具頁，Google 建議預設以 noindex（robots meta 或 `X-Robots-Tag`）或 robots.txt 阻擋，只索引為搜尋而做的內容（`developers.google.com/search/docs/monitor-debug/prevent-abuse`「Only index content meant for Search」，Last updated 2026-10-26）。

**邊界**：
- 未經使用者確認不加 noindex（禁止動作「未經確認即改動 noindex」）
- wiki-generate 文件站（範本 10.1.0 起）已將整個 `/released/*` 設為 noindex 並移出 sitemap：視為已決定，不列入決策、不建議恢復索引；檢查只確認 meta、`X-Robots-Tag` 與 sitemap 三者一致
- 不刪除頁面；本規則只決定索引與提交範圍

---

## R17 — 查詢承接分工（需 GSC 數據）

**判準**：page＋query 視圖中，同一查詢在 90 天內有 2 個以上 URL 各自取得 ≥ 20% 的該查詢曝光；或 R1 意圖落差判定本頁答不了、站內另有頁面更貼近該意圖。

**動作**：列為「需使用者決策」，附每個 URL 在該查詢的曝光、點擊、平均排名，以及 country、device 分布，選項如下：

| 選項 | 做法 |
|---|---|
| 指定主要承接頁 | 主要頁的 title／H1／內文對準該意圖（R1、R2），其他頁在正文以描述性錨文字連到主要頁 |
| 維持分工 | 兩頁意圖確實不同（例：一頁比較、一頁單品評測），各自對準自己的意圖，互相連結 |
| 不處理 | 曝光量低或使用者不打算承接該意圖，記錄理由 |

**為何**：同一查詢分散在多頁時，Google 每次只會挑一頁顯示，選到意圖不符的那頁就拿不到點擊；但共同出現曝光本身不足以證明互搶，需由使用者依頁面定位決定。

**邊界**：
- 不因 GSC 短期波動修改 URL、canonical 或加 301；合併頁面屬 R15，須另經使用者逐網址確認
- 不為承接意圖新增近似頁面（禁止動作「為查詢變體大量產生近似頁面」）

---

## R18 — 索引狀態（需 GSC URL Inspection）

**判準**：SKILL.md「Search Console 盤點」的 URL Inspection 結果中，sitemap 內的頁面任一成立：verdict 非 PASS／coverage state 不是已索引；Google 選定的 canonical 與宣告的 canonical 不同；robots.txt 或 noindex 擋下；最後爬取早於該頁 `lastmod`；爬取裝置與預期不符。

| 狀態 | 動作 | 嚴重度 |
|---|---|---|
| 應公開的頁面被 noindex／robots.txt 擋下 | 依 R3／R7.1 處理（需使用者確認） | Critical |
| Google 選定的 canonical ≠ 宣告的 canonical | 查兩頁內容重複度：重複 → 依 R17／R15 列需使用者決策；不重複 → 修正 canonical、內部連結與 sitemap 統一指向宣告頁 | High |
| 已檢索、未索引／已發現、未檢索 | 查該頁 R20 入站連結數、`depth`、`word_count`：入站少或過深 → R20 補連結；內容極少 → R16 | Medium |
| 404／soft 404 | 依 R15 | High |
| Google 選定的 canonical 在其他網域（轉載夥伴或抄襲站），AI 功能與搜尋結果改連到對方 | 列入「需人工後續」：轉載夥伴請對方對轉載頁加 noindex；未經授權的複製可提出 DMCA 申請；本站頁面確認 canonical 指向自身（Google gen-ai-attribution-factuality 2026-11-24） | High |
| 最後爬取早於 `lastmod` 超過 30 天 | 確認 sitemap 已提交、`lastmod` 正確；接 IndexNow（R12） | Low |

**邊界**：
- 每日配額 2,000 次／property：sitemap ≤ 200 頁全查；> 200 頁先查保護頁、優先改善頁、GSC 無曝光的頁面，其餘抽樣 100 頁，報告寫明抽樣範圍
- 不依 URL Inspection 的單次結果改 URL；索引狀態只用來定位原因，修正仍走對應規則
- 不在報告承諾「送出後即索引」

---

## R19 — Core Web Vitals 與行動版

**判準**：

| 來源 | 判準 |
|---|---|
| PageSpeed Insights API（`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={url}&strategy=mobile`）的 CrUX 實測資料 | LCP、INP、CLS 任一第 75 百分位超過 A7「良好」門檻 |
| 同上，無 URL 層級實測資料 | 改看 origin 層級；兩者都沒有時寫「CrUX 無資料」，不以 Lighthouse 實驗室分數判定 CWV |
| `pages[].viewport` | 為空，或不含 `width=device-width`，或含 `user-scalable=no`／`maximum-scale=1` |

**動作**：
- 量測範圍：首頁、保護頁、優先改善頁，以及每個頁面範本各一頁；行動版（`strategy=mobile`）為主
- 超標指標依實測資料指出的瓶頸（LCP 元素、長任務、版面位移元素）列出原始碼錨點與修法；修法限於可在 repo 內完成的項目（圖片尺寸與格式、`fetchpriority`、延後非關鍵 JS、預留圖片與嵌入的寬高）
- viewport 缺失或禁止縮放 → 範本改為 `<meta name="viewport" content="width=device-width, initial-scale=1">`

**嚴重度**：主要頁面 CrUX 判為「差」或 viewport 缺失為 High；「需要改善」為 Medium。

**邊界**：
- API 回 429／金鑰錯誤 → 回報原始錯誤，寫「CWV 未取得」，不以其他工具推估
- CWV 是頁面體驗訊號之一，不得承諾排名變化
- INP 取樣收緊造成的分數變差（A7）先註明，不誤判為程式回歸
- CDN、主機、第三方腳本（如 tag manager）造成的瓶頸無法改碼時列「需人工後續」

---

## R20 — 站內連結結構

**判準**（來源：`crawl_site.py` 的 `links`）：

| 欄位 | 判準 | 嚴重度 |
|---|---|---|
| `broken_links` | 站內連結指向 4xx／5xx／連不上 | High |
| `orphans`、`unreachable_from_root` | sitemap 內的頁面沒有任何站內連結，或從首頁點不到 | High |
| `redirected_links` | 站內連結指向 3xx（含多跳） | Medium |
| `deep_pages` | 距首頁 ≥ 4 次點擊；其中是保護頁、優先改善頁或 GA4 轉換頁者 | Medium（高價值頁 High） |
| `linked_not_in_sitemap` | 站內有連結、回 200 的 HTML 頁不在 sitemap | Low（R16 已決定排除者不列） |
| `generic_anchors` | 錨文字為空或屬 `{skill_dir}/references/jsons/generic_anchors.json` 的泛用詞 | Low |
| `top_inlinks` 與 GSC／GA4 對照 | 入站連結集中在法務、版本等低價值頁，保護頁或轉換頁的入站數低於站內中位數 | Medium |

**動作**：
- 失效連結：改指向正確頁面；目標已移除且無對應頁 → 移除連結
- 指向導向的連結：改成直接指向最終網址（導向本身依 R15 保留）
- 孤立頁／過深頁：從語意相關的上層頁或導覽加連結；文件站改 NAV／manifest 來源
- 泛用錨文字：改為描述目標頁主題的文字，用該頁 h1 或主題詞，不塞關鍵字
- 入站分布：在相關內容段落加連到保護頁、轉換頁的描述性連結，不在全站導覽塞連結

**邊界**：
- 導覽、頁尾的全站連結會讓每頁入站數相同，判斷入站分布時以正文連結為主；不為了平均分配權重移除使用者需要的導覽
- `crawl_site.py` 只從 sitemap 頁與首頁出發；JS 產生的連結抓不到，R11 未通過時先修 R11
- 孤立頁可能是刻意隱藏的頁面：保留或移除列「需使用者決策」，不自行刪頁或加 noindex
- 導覽由產生器管理時列「交由呼叫方」

---

## R21 — Agent 探索資源（Link header、API Catalog、auth.md）

**判準**（來源：`crawl_site.py` 的 `agent_discovery`，與 Step 2「是否提供公開 API／使用者帳號」判斷）：

| 項目 | 適用條件 | 判準 | 嚴重度 |
|---|---|---|---|
| Link header | `web_surfaces` 非空 | `home_link_header` 沒有指向站上已存在的 agent 資源（llms.txt、Markdown 版、api-catalog） | Low |
| API Catalog | 站台提供公開 API（有 OpenAPI／API 參考文件／對外 API 路由，或使用者確認） | `api_catalog.status` ≠ 200、`ctype` 不是 `application/linkset+json`，或 HEAD 無 `rel="api-catalog"` Link header | Medium |
| auth.md | 服務有使用者帳號與 OAuth 保護的 API，且 `oauth_protected_resource`／`oauth_authorization_server` 回 200 | `auth_md.status` ≠ 200 | Low |

**動作**：
- **Link header**：首頁（文件站可擴及每頁）回應加 `Link`，只列線上回 200 的資源：`</llms.txt>; rel="describedby"; type="text/plain"`、該頁 Markdown 版 `<...md>; rel="alternate"; type="text/markdown"`、有 API Catalog 時 `</.well-known/api-catalog>; rel="api-catalog"`、有 OpenAPI 時 `rel="service-desc"`、有 API 文件時 `rel="service-doc"`。依部署方式寫進 `_headers`、worker 或伺服器設定；有建置流程者由建置產生，與 R7.3 的 `<link>` 同一來源
- **API Catalog**：產生 `/.well-known/api-catalog`（RFC 9727）：`{"linkset":[{"anchor":"https://{host}/.well-known/api-catalog","item":[{"href":"{API 端點}"}]}]}`，每個 API 盡量附 `service-desc`（OpenAPI URL）、`service-doc`（文件頁）；回應 `Content-Type: application/linkset+json; profile="https://www.rfc-editor.org/info/rfc9727"`，GET 與 HEAD 都帶 `Link: </.well-known/api-catalog>; rel="api-catalog"`。部署後 `curl -sI` 確認 header
- **auth.md**：列「需使用者決策」：附 WorkOS 範本（`github.com/workos/auth.md` 的 `AUTH.md`）與所需後端端點清單；端點已存在時才依實際流程撰寫 `/auth.md`，未實作的端點不寫進檔案

**邊界**：
- 不適用時（靜態文件站、作品集、沒有 API 或帳號）列入「不執行項目」並寫原因；**不得**為拿分發布空的 api-catalog、指向不存在端點的 auth.md 或 OAuth metadata
- Link header 只指向已存在且回 200 的資源；`rel` 值只用 IANA 註冊的 relation（`describedby`、`alternate`、`api-catalog`、`service-desc`、`service-doc`），不自造 rel
- 不得宣稱這些機制提升排名或 AI 引用；它們是給 agent 的探索入口，主要搜尋引擎未宣告使用（A12）
- auth.md 為廠商協定且仍在變動（A12），內容以 Phase A-5 S8 最新抓取為準
- 第三方掃描分數（如 Cloudflare Agent Readiness）不作為成效依據，也不為了分數加入不適用的項目（A1）

---

## R22 — Agent 可存取性（無障礙樹）

AI agent 瀏覽網頁時讀的是無障礙樹，不是畫面：沒有名稱的按鈕、連結在 agent 眼中無法辨識，也無法被指定操作。Lighthouse「代理可存取性」以「無障礙功能樹狀結構格式不正確」列出這類元素（例：`Buttons must have discernible text`）。

**判準**：

| 來源 | 判準 | 嚴重度 |
|---|---|---|
| `crawl_site.py` 的 `pages[].unnamed_controls` | `button`：`<button>` 沒有可見文字、`aria-label`／`aria-labelledby`／`title`，內部圖片也沒有非空 `alt`（`aria-hidden="true"` 除外） | Medium |
| 同上 | `link`：`<a href>` 同上條件下沒有名稱 | Medium |
| 同上 | `img_no_alt`：`<img>` 完全沒有 `alt` 屬性（`alt=""` 為裝飾圖，合格） | Low |
| PageSpeed Insights（R19 的同一次量測加 `category=accessibility`） | `button-name`、`link-name`、`image-alt`、`label`、`select-name` 任一稽核未通過 | 同上分級 |

**動作**：
- 只有圖示或空內容的按鈕、連結：加描述動作的 `aria-label`（例：複製按鈕 `aria-label="Copy"`，多語頁用該頁語言），不加看不見的填充文字
- 圖片：內容圖補描述性 `alt`；裝飾圖補 `alt=""`
- 元素由函式庫或產生器輸出（例：Markdown 解析器自動加的程式碼複製按鈕）→ 追到產生層修正並升版，列「交由呼叫方」或上游修正項；不在每個專案各自用 JS 事後補屬性
- 修正後以 `crawl_site.py` 重跑確認 `unnamed_controls.counts` 歸零

**邊界**：
- `crawl_site.py` 只讀初始 HTML；由 JS 產生的元素以 PageSpeed Insights 稽核為準，兩者都沒有資料時寫「未取得」
- 只處理名稱缺失；色彩對比、焦點順序等其他無障礙項目不屬本規則，發現時列「需人工後續」
- 不得宣稱補名稱會提升排名；它影響的是 agent 能否辨識與操作頁面

---

## R23 — 更新範圍與頻率

**判準**：有部署網域，且下列任一成立：

| 檢查 | 命中條件 |
|---|---|
| 全站共用的版本字串 | 首頁、`/updates`、版本頁以外的頁面，共用區塊（`<head>`、header、footer）含會隨發版改變的值：版號、帶版本的資源檔名、建置時間 |
| 版本複製頁 | 同一主題依版本有多個可索引的 URL，內容大致相同 |
| 更新集中 | sitemap 中最近 7 天 `lastmod` 的 URL ≥ 30%，且不是首次上線 |
| HTML 無法重新驗證 | `curl -sI` 內容頁沒有 `ETag` 也沒有 `Last-Modified`，而同站 `.css`／`.md` 有（多為 CDN 改寫 HTML 的功能移除） |

**動作**：
- 共用版本字串 → 只留首頁、更新紀錄與版本頁；資源改用固定檔名並靠 `ETag` 重新驗證。由產生器管理者列「交由呼叫方」
- 版本複製頁 → 一個主題一個固定 URL，內容隨版本更新；版本專屬內容放版本頁（R16）與更新紀錄，全新主題才開新頁。合併既有頁面依 R15 逐網址詢問
- 更新集中 → 列出造成的更新批次，並告知流量冷卻風險；之後的更新依下方「每日批次」分日推送，一般 patch 版只更新內容受影響的頁面，不升共用範本
- HTML 無法重新驗證 → 列「需人工後續」：檢查 CDN 會改寫 HTML 的設定（Cloudflare 例：Email Address Obfuscation、Rocket Loader、自動注入的分析腳本）；關閉與否由使用者決定

**每日批次**（每次執行都套用，不需命中上表）：

N 為 sitemap 內本 host 的 URL 數。

| 項目 | 規則 |
|---|---|
| 7 日上限 | `max(1, ceil(N × 0.3) − 1)`，即維持在上表 30% 門檻以下 |
| 7 日已用 | 最近 7 天 `lastmod` 有變、或頁面報告 `last_pushed` 在 7 天內、或狀態為待部署的 URL 數（同一 URL 只計一次），加上今日已因內容更新而變動的 URL |
| 今日額度 | `min(ceil(7 日上限 ÷ 7), 7 日上限 − 7 日已用)`，小於 0 以 0 計。例：N = 264、已用 40 → 上限 79，今日 12 |
| 挑選順序 | 1. 今日新增的頁面（初稿在首次上線前優化完）與因內容更新而變動的頁面，套用其待修項目，不另計額度 → 2. 嚴重度高者 → 3. GSC 曝光高者（無 GSC 數據時看站內入站連結數） |
| 不挑 | 待部署、觀察中（`last_pushed` < 28 天）、需使用者決策未獲答覆、已移除的頁面 |
| 語言版本 | 同一頁的各語言版同批推送；額度大於 0 但不足一組時仍推一組 |
| 不受額度與觀察期限制 | Critical 項目、內容錯誤、安全性、破壞性變更；仍計入 7 日已用 |
| 全站項目 | robots.txt、llms.txt、HTTP header、sitemap 結構不計額度。會改到所有頁面 HTML 的共用範本變更：Critical 直接套用；其餘可逐頁啟用者隨批次推送，不能者列「需使用者決策」並註明影響頁數 |

**冷卻中不更新**（先於每日批次判定，成立時今日額度為 0）：

**1. 找斷層：與全部歷史流量比較。** 每日曝光存 `{網域}/analysis/gsc-daily.json`：`{"site": "...", "page_filter": "...", "rows": {"YYYY-MM-DD": 曝光}}`。首次拉 GSC 可取得的全部歷史（約 16 個月，`date` 維度、`dataState=final`），之後只補新日期，舊日期保留。

```bash
python3 -I {skill_dir}/scripts/traffic_break.py {skill_dir}/.doc/{網域}/analysis/gsc-daily.json
```

| 項目 | 規則 |
|---|---|
| 查詢條件 | 同一份檔案只用同一組 `site` 與 `page_filter`；加 `page` 篩選會少算部分曝光，混用會造成假斷層。要改條件就全部重拉。屬性涵蓋多個子網域時必須篩選，只取網址開頭為 `https://{host}/` 的曝光 |
| 斷層 | 連續 3 天都低於基準的 30%；第一天即下滑首日。基準為該日前 28 天內有曝光各日的中位數，至少 7 天有曝光且 ≥ 30 |
| 恢復 | 最近 7 天的中位數回到該次基準的 70%（7 天中有 4 天回到水準即成立） |

| `status` | 意義與處理 |
|---|---|
| `normal` | 照每日批次 |
| `undetermined` | 流量太低，無法判定；照每日批次，報告註明 |
| `long_decline` | 沒有斷層，但近 7 天低於歷史最高 28 天水準的一半；照每日批次，查 R1 意圖落差、R17、R18 |
| `spike_faded` | 基準達再前 28 天中位數的 2 倍以上，現在跌回那個水準：可能是暴增退燒，也可能是快速成長後崩跌，光看曝光分不出來 → 同樣依第 2 步查原因；查到第 1–4 項就依該項處理，都不成立才視為暴增退燒，照每日批次 |
| `break` | 有未恢復的斷層 → 依第 2 步查原因 |

**2. 查斷層原因。** 依序檢查，全部結果都寫進進度報告：

| 順序 | 原因 | 檢查 | 成立條件 | 處理 |
|---|---|---|---|---|
| 1 | 被封鎖 | 首頁與下滑前曝光前 20 頁的狀態碼、noindex、robots.txt | 首頁或多數頁面被擋 | 不算冷卻，照 Critical 修正 |
| 2 | 網頁被移除 | 下滑前 28 天依 `page` 取曝光，逐頁查現況：404／410、導向、不在 sitemap；對照 git 歷史的刪除與改名 | 這些頁面占下滑前曝光 ≥ 50% | 不算冷卻，依 R15 恢復頁面或補 301，逐網址經使用者同意 |
| 3 | 未收錄 | 對首頁與下滑前曝光前 10 頁跑 URL Inspection | 首頁或過半頁面「已檢索，尚未建立索引」「已發現，尚未檢索」 | 不算冷卻，依 R18 處理，照每日批次 |
| 4 | 變動太積極 | 下滑首日前 14 天內更新過日期的頁面占比：取下滑當時的 sitemap 或日期檔版本（git 歷史），取不到時用現行 sitemap 並註明為下限 | ≥ 30% | **冷卻**，暫停更新 |
| 5 | 原因未定 | 以上皆非 | — | 暫停更新並詢問使用者；`--scheduled` 時只列入「待你決定」 |

第 2 項未達 50% 時仍列出被移除的頁面與占比。core update 進行中或結束未滿 7 天時註明無法區分；它不取代上述檢查。人工處置讀不到，一律請使用者確認。

**3. 冷卻期間：**

| 項目 | 規則 |
|---|---|
| 記錄 | config `cooldown`：`{"since": 下滑首日, "baseline": 基準, "cause": "aggressive" 或 "unknown"}`，取自腳本輸出；恢復後移除 |
| 暫停範圍 | 不改頁面、日期、`lastmod`，不送 IndexNow，不部署；呼叫方的內容更新一併暫停。只更新報告 |
| 例外 | Critical、內容錯誤、安全性、破壞性變更：列出頁數與理由，由使用者決定是否仍要更新；`--scheduled` 時只列入「待你決定」 |
| 恢復後 | 回到每日批次，累積的更新依額度分日推送，不一次補上 |
| 滿 28 天未恢復 | 流量可能已穩定在新水準，請使用者決定是否恢復更新，選擇寫入 config `decisions`；同意恢復後同一次斷層不再暫停 |
| 無 GSC 數據 | 寫「冷卻：無法判定」，照每日批次 |

各項門檻為本 skill 自訂。長假造成連續 3 天低流量時可能誤判，流量恢復後會自動解除。

超出額度的內容更新整頁延後（正文、日期、`lastmod` 一起），不先上正文再補日期，也不為了進批次而改日期。

**流量冷卻風險**：短期內大量變動 sitemap `lastmod` 與頁面日期，可能讓全站流量冷卻一段時間（使用者 2026-12-30 提出的觀察）。官方文件可佐證的部分：

| 來源（2026-12-30 實抓） | 內容 |
|---|---|
| `site-move-with-url-changes` | 網站有任何重大變更，重爬與重新索引期間排名可能波動；中型網站搬遷約需數週以上，並建議大站先移一部分測試影響 |
| `build-sitemap` | `lastmod` 只在持續且可驗證為真時採用 |
| `creating-helpful-content` | 自評題：內容沒有實質變動，卻改頁面日期讓它看起來較新 |

**為何**：Google 爬蟲支援以 `ETag`／`If-None-Match` 判斷內容未變（`developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers`，HTTP caching），`lastmod` 只在持續可驗證為真時採用、且應反映主要內容、結構化資料或連結的實質更新（`build-sitemap`）。未改內容的頁維持位元組不變，才能分辨哪些頁真的更新。

**邊界**：
- 流量冷卻是使用者觀察，官方沒有說明大量更新 `lastmod` 或日期會受處罰，30% 門檻與每日額度也是本 skill 自訂：報告寫「風險」，不寫成 Google 規則；流量下滑時列為可能原因之一，仍先查人工處置、索引狀態與 core update
- 不為了減少更新而延後修正錯誤內容，也不把有實質改動的頁留在舊 `lastmod`
- 同時維護多個主版本、讀者確實需要舊版文件的專案，可保留版本化 URL，舊版 canonical 或 noindex 由使用者決定
- 嚴重度一律 Low；版本複製頁為 Medium

---

## 禁止動作（違反即刪除該建議，不保留）

| 反模式 | 為何禁止 |
|---|---|
| 關鍵字堆砌（title / description / 內文重複塞詞） | 直接觸發垃圾內容判定 |
| title／description 與頁面內容不符（為了熱度放入該頁沒講的詞、描述頁面上不存在的功能或資訊） | 誤導點擊屬垃圾內容訊號；Google 也會改寫與內容不符的 title link，熱度詞反而不會出現 |
| 為查詢變體大量產生近似頁面 | Google 明列為 scaled content abuse |
| 標註頁面上不存在的內容（假 FAQ、假評分、假作者） | 結構化資料垃圾，會被人工處分 |
| 隱藏文字、以 CSS 藏關鍵字、cloaking | 明確違規 |
| 宣稱 llms.txt 有 SEO／AI 可見度效果 | 與官方立場衝突（A3） |
| 承諾排名或流量成長幅度 | 無法驗證；研究數據只能標為研究結論 |
| 在 `code_type` 無 web surface 時虛構頁面優化 | 幻覺；該類專案的 surface 是 R8–R10 |
| 大量頁面套用同一份樣板 description / OG | 重複內容訊號，且對使用者無資訊價值 |
| 未經確認即改動 `noindex`、robots.txt 封鎖規則、遠端 repo metadata | 這些是有意的營運決策，誤改後果外顯 |
| 內容未實質變動卻更新 `dateModified` / 可見日期 | 操弄新鮮度訊號；Google 要求日期反映實際更新（A10），spam policies 已涵蓋 AI 回答（A1） |
| 購買、交換或自行散布站外提及（論壇灌文、假評測、付費置入未揭露） | Google 明列追求不真實的提及沒有幫助（A1）；付費置入未揭露屬 spam policies 範圍 |
| 以「GEO 技巧」改寫既有內容（塞統計、塞引言、改句式） | 綜述研究顯示無穩定跨平台因果效果，且可能損害檢索（A8） |
| 依 user-agent 對 AI bot 回傳不同內容 | cloaking |
| 寫入沒有佐證的經驗或驗證宣稱（「實測」「我們測試過」「使用一個月」「驗證有效」「tested」「verified」等）到 title、description、H1、內文或 JSON-LD | 原始碼、內文或使用者提供的資料找不到佐證即刪除或改為可核對的描述；Google 生成式 AI 內容文件要求發布前人工核對 AI 產出（含 title、meta description、結構化資料），評論頁須有親身使用的證據 |

---

## 嚴重度定義

| 級別 | 判準 |
|---|---|
| **Critical** | 導致頁面無法被索引或無法被引用（全站 Disallow、誤設 noindex、封鎖檢索型 bot、canonical 指向錯誤頁、主要內容僅存在於 CSR） |
| **High** | 主要頁面缺 title / description / h1，結構化資料解析失敗，多語站缺 hreflang，站內失效連結、孤立頁，Google 選定的 canonical 與宣告不符，主要頁面 CWV 為「差」或缺 viewport |
| **Medium** | 缺 sitemap、缺 OG、標題階層混亂、套件登錄頁 metadata 空白、未驗證 GSC / BWT、內容頁缺 `dateModified` |
| **Low** | 長度超標、實體名稱寫法不一致、缺 `Sitemap:` 指令 |
