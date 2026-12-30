# seo-optimize - 技術文件

最後更新：2026-12-30

> 返回 [README](./README.zh.md)

## 前置需求

- 可載入 `SKILL.md` skill 並執行 shell 指令的 agent harness
- harness 提供網路搜尋、WebFetch 與互動式選項詢問（如 `AskUserQuestion`）工具
- Python 3.10 或更高版本（三支腳本僅使用標準函式庫）
- 對外網路連線（Step 1 研究、Phase B 競品研究、線上爬取與 Google Trends 都需實際連線）
- `gh` CLI 且已登入（Phase B-2 以 `gh api` 搜尋高星 repo；R9 以 `gh repo view` 讀現況，使用者同意後執行 `gh repo edit`）
- 選用：harness 內可用的 Search Console 與 GA4 唯讀工具（啟用 GSC 盤點、URL Inspection、R17、R18 與轉換分析）

網路不可用時，skill 會明確告知本次依據為 `knowledge_anchors.md` 的快照日期，不會靜默沿用。

## 安裝

`<skills-dir>` 為所用 harness 掃描的 skill 目錄。

### 從 GitHub 複製

```bash
git clone https://github.com/agenvoy/skill-seo-optimize.git \
    <skills-dir>/seo-optimize
```

### 確認安裝

```bash
ls <skills-dir>/seo-optimize/SKILL.md
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py . > /dev/null && echo ok
```

安裝完成後，於 harness 中以 `/seo-optimize` 呼叫即可。

## 設定

所有產出集中在 skill 層的 `{skill_dir}/.doc/`，依網域分資料夾，不寫入專案目錄。

### 產出結構

```
{skill_dir}/.doc/
├── author.json                     # 作者名稱與 same_as，跨網域共用
├── research/{yyyy-MM-dd}.md        # Phase A 報告，建立後 24 小時內沿用
└── {網域}/
    ├── config.json                 # 關鍵字、競品、one_liner、decisions、last_analyzed／last_optimized
    ├── research/{yyyy-MM-dd}.md    # Phase B／C digest
    ├── pages/{slug}.md             # 每個網頁一份：狀態、待修項目、推送紀錄
    ├── plan/{yyyy-MM-dd_HH-mm}.md
    ├── applied/{yyyy-MM-dd_HH-mm}.md
    └── analysis/                   # GSC／GA4／CWV／URL Inspection 摘要與舊網址清單
```

| 項目 | 規則 |
|------|------|
| `{網域}` | hostname 的 `.` 換成 `-`：`https://docs.example.com` → `docs-example-com` |
| 網域來源 | 使用者給的 URL → `robots.txt` 的 `Sitemap:`、既有 canonical、`wrangler.toml` → GitHub repo `homepageUrl`；有 web surface 卻推不出時詢問 |
| 無 web surface 的套件 | 不問網域，資料夾用 `github-com-{owner}-{repo}` |
| 子網域 | 未指定時只分析 apex 網域，子網域各自一個資料夾 |

### 作者資訊（`author.json`）

R10 Person 節點的 `sameAs` 必含清單；不存在時詢問一次後寫入。

```json
{
  "author_name": "Jane Doe (王小明)",
  "author_name_zh": "王小明 (Jane Doe)",
  "author_url": "https://example.com/",
  "same_as": ["https://example.com/", "https://github.com/janedoe"]
}
```

### 網域目標設定（`config.json`）

Step 3 依競品與熱度設計關鍵字並詢問後寫入；後續執行載入並複述一行目前設定，帶 `--reset` 時清除後重新設計。

```json
{
  "primary_keywords": ["go scheduler", "golang cron library"],
  "secondary_keywords": ["task scheduling", "fsnotify hot reload"],
  "locales": ["en", "zh-Hant"],
  "locale_policy": "per-language-full",
  "engines": ["google", "google-ai", "chatgpt", "perplexity", "claude"],
  "has_physical_location": false,
  "domain": "https://example.com",
  "keyword_research": "2026-10-06",
  "last_analyzed": "2026-10-21",
  "last_optimized": "2026-10-07",
  "keyword_volume": {"checked": "2026-10-06", "anchor": "golang", "geo": ["WW", "TW"], "terms": {"go scheduler": {"geo": "WW", "avg": 3.1, "recent12w": 3.4, "recent4w": 3.0}}},
  "competitors": [{"name": "robfig/cron", "type": "same"}],
  "decisions": [{"item": "title", "value": "只寫姓名與身分定位，不列專案名稱", "since": "2026-10-27"}],
  "one_liner": {
    "en": "A Go task scheduler with cron syntax, dependency chains, and fsnotify hot reload",
    "zh": "Go 任務排程器，支援 cron 語法、任務相依鏈與 fsnotify 熱重載"
  }
}
```

| 欄位 | 來源 | 說明 |
|------|------|------|
| `primary_keywords`／`secondary_keywords` | Step 3 詢問 | 候選須同時具備原始碼能力、Phase B ≥ 2 來源出現、B-5 有熱度；冷僻詞不採用 |
| `locales` | 專案實際語言版本 | 依存在的語言版本填寫 |
| `locale_policy` | 固定值 | `per-language-full`：每個語言各自完整優化、語言間等權 |
| `engines` | 固定值 | Google 一般搜尋、AI Overviews·AI Mode、ChatGPT、Perplexity、Claude |
| `has_physical_location` | 詢問 | `true` 時觸發 `LocalBusiness` schema 與 GBP 建議 |
| `domain` | 網域來源規則 | 無 web surface 的套件不填 |
| `keyword_research` | Phase B 執行日 | 距今 ≥ 90 天時重跑 Phase B |
| `keyword_volume` | Step 3.2 | anchor、geo 與主要關鍵字量測值；`recent4w` 跌破記錄值 50% 時重跑 Phase B |
| `competitors` | B-4 | 競品與同型（`same`）／異型（`opposite`） |
| `decisions` | 使用者或呼叫方指示 | 已定案的站台決策，Step 3 不重問、規劃不提出衝突項 |
| `one_liner` | Step 4 依 R9 設計 | README 簡短描述、GitHub repo description 與 topics 的單一來源 |
| `ai_usage` | 詢問（R13） | AI 訓練、AI 即時輸入、搜尋使用三類的允許與否 |
| `last_analyzed`／`last_optimized` | Step 4／Step 6 | 供跨網域 review；28 天觀察期依 `pages/{slug}.md` 的 `last_pushed` 逐頁計算 |

### 固定預設（不再詢問）

| 項目 | 固定值 | 影響 |
|------|--------|------|
| 地區／語言 | 每個語言版本各自完整優化 | 各語言的 title／description／JSON-LD／`og:locale` 以該語言撰寫；`en` 熱度量全球、`zh` 量台灣 |
| 目標引擎 | 全部 | 因 OAI-SearchBot 為 HTML-only parser，「主要內容存在於初始 HTML」永遠最高優先，CSR-only 站台列 Critical |

## 使用方式

### 基本用法

```bash
/seo-optimize
```

對當前目錄跑完整流程：研究 → 分析 → 競品 → 設計關鍵字 → 熱度複查 → 補研究 → 頁面報告 → 今日批次 → 規劃 → 確認 → 套用 → 驗證。

### 只產出規劃

```bash
/seo-optimize --plan
```

流程止於 Step 4，產出 `{skill_dir}/.doc/{網域}/plan/{yyyy-MM-dd_HH-mm}.md`與 `pages/` 下的頁面報告，不修改任何專案檔案。

### 指定專案並重設目標

```bash
/seo-optimize ./my-site --reset
```

清除該網域的 `config.json`，重跑 Phase B 並重新設計關鍵字；`domain`、`ai_usage` 等既有欄位保留不重問。

### 由其他流程呼叫

```bash
/seo-optimize /path/to/project
```

檢查範圍由 Step 2 偵測決定，不由呼叫來源決定：`origin` 為 `github.com` 時必檢 R9；`web_surfaces` 非空時檢查頁面層與爬蟲指令；`code_type` 為 `library`／`cli` 時檢查 R8、R10。呼叫方指明由它產生的檔案只檢查不修改，修正項標「交由呼叫方」；呼叫方同樣只套用規劃的今日批次與全站項目。

### 手動執行分析器

```bash
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py ./my-site \
    | jq '{code_type, web_surfaces, crawler_directives}'
```

路徑不存在時輸出 `{"error": "Path does not exist: ..."}`；未帶參數時印出用法並以 exit code `1` 結束。

### 爬取線上站

```bash
git log --diff-filter=D --name-only --format= -- 'public/*.html' \
    | sed 's#^public/##' > legacy.txt
python3 -I <skills-dir>/seo-optimize/scripts/crawl_site.py https://example.com \
    --legacy legacy.txt --limit 500 \
    | jq '{status_counts, probes, legacy, broken: .links.broken_links}'
```

origin 未以 `http://`／`https://` 開頭時輸出 `[Invalid] origin: ...` 並以 exit code `1` 結束；舊網址清單讀不到時輸出 `[Not found] legacy: ...`。

### 量測關鍵字熱度

```bash
python3 -I <skills-dir>/seo-optimize/scripts/trends.py \
    --anchor "golang" --geo WW --hl en-US \
    "go scheduler" "golang cron" "cron library"
```

```json
{
 "anchor": "golang",
 "time": "today 12-m",
 "columns": ["term", "avg", "recent12w", "recent4w"],
 "geo": {"WW": {"rows": [["golang", 62.4, 60.1, 58.3], ["go scheduler", 3.1, 3.4, 3.0]], "errors": []}}
}
```

每批最多 4 個詞加 anchor，跨批次以 anchor 換算到同一尺度；被限流的批次記入 `errors`，不中斷其他批次。

## 命令列參考

### Slash Command 參數

| 參數 | 預設 | 說明 |
|------|------|------|
| `PROJECT_PATH` | 當前目錄 | 專案根目錄 |
| `--plan` | — | 只產出優化規劃，不修改任何檔案 |
| `--reset` | — | 清除 `{skill_dir}/.doc/{網域}/config.json`，重新設計關鍵字 |

### 腳本

| 腳本 | 語法 | 說明 |
|------|------|------|
| `analyze_seo.py` | `analyze_seo.py <project_path>` | 本地原始碼盤點，輸出 JSON |
| `crawl_site.py` | `crawl_site.py <origin> [--legacy FILE] [--limit N]` | 爬取單一 host；`--limit` 預設 `2000` |
| `trends.py` | `trends.py --anchor TERM [--geo G1,G2] [--time T] [--hl HL] TERM...` | Google Trends 相對熱度；`--geo` 預設 `US`（`WW` 為全球），`--time` 預設 `today 12-m`，`--hl` 預設 `en-US` |

### 工作流程

| Step | 名稱 | 產出／行為 |
|------|------|-----------|
| 1 | 研究 | 有 24 小時內建立的報告則沿用；否則 Phase A：A-1 十二組查詢、A-2 五個一手來源實抓、A-5 標準與提案追蹤；必要時就地更新 `knowledge_anchors.md` |
| 2 | 分析 | 讀上次 plan／applied；`analyze_seo.py` 盤點；有部署網域則 `crawl_site.py`、PageSpeed Insights、GSC／URL Inspection／GA4；研究目標內容並對照 Step 1 報告找缺口 |
| 2.5 | 競品 | Phase B：B-1 第一頁、B-2 GitHub 高星、B-3 Hacker News、B-4 競品用詞、B-5 熱度 |
| 3 | 設計 | 依熱度 × 競品交集 × 原始碼能力設計候選，詢問關鍵字、在地性、AI 使用 |
| 3.2 | 複查 | 要放進 title／description／H1 的詞組重量熱度，附表由使用者篩選 |
| 3.5 | 補研究 | Phase C：依在地性與目標引擎追加查詢 |
| 4 | 規劃 | 比對 `CHANGELOG.md` 破壞性變更與 R1–R23，每個網頁建立或更新一份報告，挑出今日批次，產出 plan，呈現摘要並等待確認 |
| 5 | 套用 | 只套用規劃中列出且未被否決的項目，限今日批次頁面與全站項目 |
| 6 | 驗證 | 產出 applied 與自我檢查清單；已推送頁面改為觀察中；回應最後列「本次發現的新規範」 |

### 研究來源分級

| Tier | 來源 | 採信度 |
|------|------|--------|
| 1 | `developers.google.com/search`、Search Central Blog、`web.dev`、OpenAI／Anthropic／Perplexity crawler 文件、`schema.org` | 最高，直接推翻其他層級 |
| 2 | SE Ranking／Ahrefs／Semrush／Whitespark 量化研究、GEO 學術論文 | 高；須標註樣本數與時間 |
| 3 | Search Engine Land、Search Engine Journal、具名顧問 | 中；僅補充解讀 |
| 4 | AEO／GEO SaaS 廠商指南 | 預設不採信（利益衝突） |

### 標準追蹤（A-5）

| 來源 | 追蹤內容 |
|------|----------|
| IANA well-known URIs 註冊表 | AI／agent／MCP 相關後綴的新增與狀態 |
| IETF aipref、webbotauth | draft 版號、WGLC、RFC 進度 |
| llmstxt.org、Cloudflare Content Signals | 規格版本與語法 |
| MCP Server Card、auth.md、Cloudflare Agent Readiness | well-known 路徑、必要端點、檢查項目 |
| Google／OpenAI／Anthropic crawler 頁、Bing Webmaster Blog | 是否宣告支援 `Content-Usage`、Content-Signal、TDMRep、llms.txt |

### 分析器輸出 JSON（`analyze_seo.py`）

| 欄位 | 說明 |
|------|------|
| `code_type` | `library`／`cli`／`web-app`／`docs-site`／`static-site`／`unknown` |
| `web_surfaces` | 依 `public`／`dist`／`docs` 等目錄分組的可部署站台（`root`、`page_count`、`has_index`、`kind`） |
| `web_framework` | 依設定檔偵測：`next`、`astro`、`nuxt`、`sveltekit`、`docusaurus`、`mkdocs`、`hugo`、`jekyll`、`vitepress`、`gatsby`、`remix`、`vite` |
| `deploy_targets` | 根目錄存在的部署設定（`wrangler.toml`、`vercel.json`、`netlify.toml`、`Dockerfile` 等） |
| `git_remote` | `.git/config` 中第一個 remote URL |
| `package_metadata` | npm／Go module／PyPI／Packagist 的 name、description、keywords |
| `crawler_directives` | robots.txt、user-agent、被封鎖的訓練型與檢索型 bot、`Sitemap:` 指令、sitemap 檔與產生器、llms.txt、manifest |
| `metadata_apis` | metadata 撰寫位置（Next `metadata`、`useSeoMeta`、`useHead`、`<svelte:head>`、Helmet、inline JSON-LD、hreflang）與 IndexNow 呼叫 |
| `pages` | 每個 HTML 頁的 title 與顯示寬度、description 與顯示寬度、canonical、lang、robots、OG、Twitter、JSON-LD 類型／解析失敗數／`dateModified`／`jsonld_missing`／`jsonld_no_rich_result`、`viewport`、`data_nosnippet`、`site_verification`、`csr_shell`、hreflang、h1、h2 數、字數（上限 200 筆） |
| `contents` | 每個 Markdown 檔的 frontmatter title／description／keywords、h1、字數（上限 200 筆） |

title／description 長度以顯示寬度計：CJK 與全形字元計 2、其餘計 1。`jsonld_missing` 依 `references/jsons/schema_required.json` 的 Google rich result 必填屬性判定；`csr_shell` 為 `true` 表示頁面只有空的 SPA 掛載點且字數少於 50。

### 爬取器輸出 JSON（`crawl_site.py`）

| 欄位 | 說明 |
|------|------|
| `robots_txt`、`sitemaps`、`sitemap_url_count` | robots.txt 狀態與內容、sitemap 來源與 URL 數 |
| `foreign_hosts_in_sitemaps` | sitemap 索引中其他 host 的 sitemap，只計數不爬 |
| `status_counts` | 各 HTTP 狀態碼頁數 |
| `composition` | sitemap URL 依路徑前綴的占比（前 10 名） |
| `probes` | `missing_page`、`http_root`、`index_html`、`slash_variant`、`html_variant` 的導向鏈 |
| `legacy` | 舊網址清單每一筆的導向鏈 |
| `links` | 站內連結圖：失效、孤立頁、深度 ≥ 4、指向導向的連結、泛用錨文字（`references/jsons/generic_anchors.json`）、入站分布 |
| `agent_discovery` | 首頁 Link header、`/.well-known/api-catalog`、`/auth.md`、OAuth metadata、`/openapi.json` |
| `pages` | 每頁 `<head>` 盤點，含 `viewport`、`jsonld_missing`、`depth`、`inlinks` |

### 規則路由

| 情境 | 生效規則 |
|------|----------|
| `web_surfaces` 非空 | R1–R7、R10–R23 |
| `code_type` 為 `library` 或 `cli` | R8、R10 |
| `git remote` 為 `github.com` | R9，不論 `code_type` 與有無 web surface |
| 兩者皆成立 | 全部，且兩邊描述與關鍵字須一致 |
| 無 web surface 的 `library`／`cli` | 告知無 web SEO surface，僅 R8、R10（GitHub 另跑 R9） |

### 規則一覽

| 規則 | 範圍 | 觸發判準 |
|------|------|----------|
| R1 | Title | 空、顯示寬度 > 60、重複、未含主要關鍵字、與頁面內容不符；GSC 意圖落差；定義型頁面可改問句 |
| R2 | Meta description | 缺失、顯示寬度 > 160、全站同句、與 title 相同、描述頁面沒有的內容 |
| R3 | Canonical／robots meta／lang／hreflang | 缺或指錯 canonical、缺 `lang`、誤設 `noindex`、多語站 hreflang 缺漏或不互指 |
| R4 | Open Graph／Twitter Card | 缺 `og:title`／`og:description`／`og:image`／`og:url` 任一 |
| R5 | 標題階層 | h1 數 ≠ 1、h1 與 title 脫節、長頁無 h2、主內容與導覽無法區分 |
| R6 | JSON-LD | 內容符合 schema 語意但未標註、解析失敗、缺必填屬性、缺 `dateModified` |
| R7 | robots.txt／sitemap／llms.txt | 封鎖檢索型 bot、缺 sitemap 或頁數不符、有 web surface 卻無 llms.txt |
| R8 | 套件登錄頁 | description 空或未含關鍵字、keywords 空 |
| R9 | GitHub repo 與 README | description、topics、homepage 與 `one_liner` 不一致 |
| R10 | 實體一致性 | 專案名／作者名寫法不一致、Person `sameAs` 未涵蓋 `author.json` |
| R11 | 初始 HTML | `csr_shell` 為 `true` |
| R12 | 索引提交與量測 | 未驗證 GSC／Bing Webmaster Tools、有部署流程卻未接 IndexNow |
| R13 | AI 使用偏好宣告 | A12 中可實作的機制未宣告或語法過時 |
| R14 | Favicon | 缺 favicon、非 1:1、小於 48x48 或僅 SVG |
| R15 | 網址遷移與導向 | 不存在路徑回 3xx、多跳或 302／307、舊網址導回首頁 |
| R16 | 索引範圍 | 非主要內容前綴占 sitemap ≥ 30%、薄頁模板、使用者產生頁可被索引 |
| R17 | 查詢承接分工 | 同查詢有 2 個以上 URL 各取得 ≥ 20% 曝光 |
| R18 | 索引狀態 | URL Inspection 未索引、Google 選定 canonical 不同、被擋、爬取早於 `lastmod` |
| R19 | Core Web Vitals 與行動版 | CrUX LCP／INP／CLS 第 75 百分位超標、缺 viewport |
| R20 | 站內連結結構 | 失效連結、孤立頁、過深、指向導向、泛用錨文字 |
| R21 | Agent 探索資源 | Link header、API Catalog、auth.md 指向不存在或與實際 API／OAuth 不符 |
| R22 | Agent 可存取性 | 按鈕、連結或圖片沒有名稱 |
| R23 | 更新範圍與頻率 | 全站共用版本字串、版本複製頁、最近 7 天 `lastmod` 的 URL ≥ 30%、HTML 無 `ETag`；每日批次每次執行都套用 |

### 每日批次

| 項目 | 規則 |
|------|------|
| 7 日上限 | `max(1, ceil(N × 0.3) − 1)`，N 為 sitemap 內本 host 的 URL 數 |
| 今日額度 | `min(ceil(上限 ÷ 7), 上限 − 7 天內變動或推送的 URL 數)`，最低為 0 |
| 挑選順序 | 今日本來就要更新的頁面 → 嚴重度高者 → GSC 曝光高者 |
| 不挑 | 推送未滿 28 天、待使用者決策、已移除的頁面 |
| 不受限制 | Critical 項目、內容錯誤、安全性、破壞性變更 |
| 日期 | 只有批次中可見正文有變的頁面更新日期、`lastmod` 並送出 IndexNow |

**流量冷卻風險：** 短期內大量變動 `lastmod` 與頁面日期，可能讓全站流量冷卻一段時間。這是使用者觀察，不是 Google 明文規則；Google 只說明重大變更後重新爬取期間排名可能波動，且 `lastmod` 可驗證為真才採用。30% 門檻與每日額度由本 skill 自訂。

### Crawler 分類

| 類別 | User-agent | 封鎖後果 |
|------|------------|----------|
| 訓練型 | `GPTBot`、`ClaudeBot`、`Google-Extended`、`Applebot-Extended`、`Meta-ExternalAgent`、`Bytespider`、`CCBot`、`anthropic-ai`、`cohere-ai`、`Amazonbot` | 僅退出模型訓練，不影響引用 |
| 檢索型 | `OAI-SearchBot`、`ChatGPT-User`、`Claude-SearchBot`、`Claude-User`、`PerplexityBot`、`Perplexity-User`、`Googlebot`、`Bingbot`、`Applebot`、`DuckAssistBot` | 放棄該引擎的引用資格 |
| 使用者觸發型 | `Google-Agent`、`ChatGPT-User`、`Perplexity-User`、`Claude-Agent` | 多數不遵守 robots.txt，需在 CDN／WAF 層處理（`Claude-User` 遵守） |

`User-agent: *` 搭配 `Disallow: /` 同時計入訓練型與檢索型。`Google-Extended` 不影響 AI Overviews／AI Mode。

### 嚴重度

| 級別 | 判準 |
|------|------|
| Critical | 頁面無法被索引或引用：全站 Disallow、誤設 noindex、封鎖檢索型 bot、canonical 指錯、主要內容僅存在於 CSR |
| High | 主要頁面缺 title／description／h1、JSON-LD 解析失敗、多語站缺 hreflang、失效連結、孤立頁、Google 選定 canonical 不符、CWV 為「差」或缺 viewport |
| Medium | 缺 sitemap、缺 OG、標題階層混亂、套件登錄頁 metadata 空白、未驗證 GSC／BWT、內容頁缺 `dateModified` |
| Low | 長度超標、實體名稱不一致、缺 `Sitemap:` 指令 |

過時參數相關項目一律排在 Low 之後的「過時參數」段。

### 禁止動作

| 反模式 | 原因 |
|--------|------|
| 關鍵字堆砌、title／description 放入該頁沒講的熱度詞 | 垃圾內容訊號，Google 也會改寫 title |
| 為查詢變體大量產生近似頁面 | scaled content abuse |
| 標註頁面上不存在的內容（假 FAQ、假評分、假作者） | 結構化資料垃圾 |
| 宣稱 llms.txt 有 SEO／AI 可見度效果 | 與官方立場衝突 |
| 承諾排名或流量成長幅度 | 無法驗證 |
| 無 web surface 時虛構頁面優化 | 幻覺 |
| 未經確認改動 `noindex`、robots.txt 封鎖、遠端 repo metadata | 屬營運決策，誤改後果外顯 |
| 內容未變動卻更新日期 | 操弄新鮮度訊號 |
| 購買或自行散布站外提及 | 不真實的提及沒有幫助，付費置入未揭露屬違規 |
| 以「GEO 技巧」改寫既有內容 | 無穩定跨平台因果證據 |
| 依 user-agent 對 AI bot 回傳不同內容 | cloaking |
| 寫入沒有佐證的「實測」「verified」等宣稱 | Google 要求 AI 產出經人工核對 |

### 套用界線

| 項目 | 行為 |
|------|------|
| 規劃外的修改 | 一律不做 |
| 今日批次外的頁面 | 內容、日期與 `lastmod` 不變，待修項目留在頁面報告 |
| 標為「需使用者決策」的項目 | 未獲答覆前不動 |
| `gh repo edit` | 以 `AskUserQuestion` 附完整指令詢問，同意才執行並以 `gh repo view` 驗證 |
| 建置產物 | 不直接改，改來源後重跑建置 |
| 由產生器或呼叫方管理的檔案 | 不改，列「交由呼叫方」附規則編號與建議值 |
| git | 不執行 `commit`／`push`／`tag` |
