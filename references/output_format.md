# Output Format

四種產出：**優化規劃**（Step 4，取得確認前）、**執行結果**（Step 6，套用後）、**頁面報告**（Step 4 每個網頁一份，Step 6 更新狀態）與**進度報告**（每個網域一份，每次執行更新）。皆使用繁體中文，技術術語保留英文。

---

## 一、優化規劃 `plan/{yyyy-MM-dd_HH-mm}.md`

```markdown
# {project_name} SEO / AEO 優化規劃

## 目標設定

| 項目 | 值 |
|---|---|
| 主要關鍵字 | {primary_keywords} |
| 次要關鍵字 | {secondary_keywords} |
| 目標地區 / 語言 | {region} / {locale} |
| 目標引擎 | {engines} |
| 實體營業地點 | {有 / 無} |

## 專案盤點

| 項目 | 值 |
|---|---|
| code_type | {library / cli / web-app / static-site / docs-site} |
| web surface | {路徑與頁數；無則寫「無 web surface」} |
| 套件登錄 | {npm / pkg.go.dev / PyPI / Packagist / 無} |
| 正式網域 | {domain；未確認則寫「未確認」} |
| 研究依據 | `{網域}/research/{yyyy-MM-dd}.md`（Phase B／C）＋ `research/{yyyy-MM-dd}.md`（Phase A） |
| 上次分析 | `plan/{yyyy-MM-dd_HH-mm}.md`／`applied/{yyyy-MM-dd_HH-mm}.md`；無則寫「首次分析」 |
| 距上次優化 | `last_optimized` 與距今天數；觀察中（`last_pushed` < 28 天）的頁數；比較區間有 core update 干擾時加註；無則寫「未曾套用」 |
| Search Console | `{property}`、{起}–{訖}（PT）、`dataState`、search type；未偵測到工具或未取得時寫原因 |

## Search Console 盤點

全站總計：{clicks} 點擊／{impressions} 曝光／CTR {ctr}／平均排名 {position}（不帶 dimension 的查詢）

| 類別 | URL | 點擊 | 曝光 | CTR | 平均排名 | 理由 |
|---|---|---|---|---|---|---|
| 保護 | {url} | | | | | {依據} |
| 優先改善 | {url} | | | | | {對應 R1 意圖落差／R17 與主要查詢} |

未取得的值寫「未取得」，不補 0。未偵測到 GSC 工具或未取得時，整段寫一行原因。

## 自然搜尋轉換

| 落地頁 | sessions | keyEvents | engagementRate | 備註 |
|---|---|---|---|---|

GA4 未取得或未設定轉換時，整段寫一行原因。

## 索引狀態與 CWV

| URL | verdict／coverage | Google canonical | 最後爬取 | LCP | INP | CLS |
|---|---|---|---|---|---|---|

寫明 URL Inspection 抽樣範圍與 CWV 資料層級（URL／origin）；未取得的值寫「未取得」。

## 站內連結

| 指標 | 數量 | 代表例 |
|---|---|---|
| 失效連結／孤立頁／過深頁／指向導向／泛用錨文字 | | |

## 與上次分析的差異

| 上次項目 | 上次狀態 | 本次狀態 |
|---|---|---|
| {項目} | {未套用／需人工後續／需使用者決策／已套用} | {已解決／仍存在（延續）／已回退} |

首次分析寫「首次分析」，不列表。

## 優化方向

{2–4 句。說明本專案在目標關鍵字下的處境，以及為何選擇下列這組動作。
不寫通用 SEO 常識，只寫由本次分析與研究得出的判斷。}

## 今日批次

| N | 7 日上限 | 7 日已用 | 今日額度 | 待推送 | 待部署 | 觀察中 | 需決策 | 無需處理 |
|---|---|---|---|---|---|---|---|---|

| URL | 頁面報告 | 最高嚴重度 | 選入理由 |
|---|---|---|---|

今日沒有可推送頁面時寫「無」與原因。

## 全站項目

| # | 規則 | 檔案 | 影響頁數 | 動作 |
|---|---|---|---|---|

## 待執行項目

頁面層只列今日批次的項目。依嚴重度排序。每項必須可對應 `optimization_rules.md` 的規則編號。

### Critical

#### C1. {標題}

- **規則**：{R7.1}
- **檔案**：`{path}`{:line}
- **現況**：{實際觀察到的內容，引用原文}
- **動作**：{具體要改成什麼}
- **依據**：{research digest 或 knowledge_anchors 的哪一條}

**變更預覽**：
\`\`\`diff
- {before}
+ {after}
\`\`\`

### High
...
### Medium
...
### Low
...

### 過時參數（最低優先）

依 Step 1 報告「過時參數」，目標仍在使用或可能被新增的過時項目。

| 參數 | 檔案 | 狀態 | 動作（移除／保留） | 依據 |
|---|---|---|---|---|

## 需使用者決策

| 項目 | 需確認什麼 | 未確認的影響 |
|---|---|---|
| {正式網域} | {canonical / sitemap 要用哪個網域} | {無法產生 canonical} |

## 不執行項目

{列出分析中出現、但依 optimization_rules.md 邊界條款判定為「不該做」的項目，附原因。
此段的作用是讓使用者知道哪些常見建議被刻意排除，例如：}

| 項目 | 不執行原因 |
|---|---|
| 產生 FAQ 頁 | 使用者未主動提及 |
```

---

## 二、執行結果 `applied/{yyyy-MM-dd_HH-mm}.md`

```markdown
# {project_name} SEO / AEO 優化執行結果

> 規劃：`plan/{yyyy-MM-dd_HH-mm}.md`

## 已套用

| # | 規則 | 檔案 | 變更 |
|---|---|---|---|
| C1 | R7.1 | `public/robots.txt` | 移除全站 Disallow |

## 未套用

| # | 規則 | 原因 |
|---|---|---|
| M3 | R4 | 找不到 OG 圖檔，需使用者提供 |

## 需人工後續

- [ ] {項目，例：R9 `gh repo edit --description "..."`（使用者於詢問時否決，未執行）}

## 驗證方式

{列出使用者可自行驗證的具體指令或 URL，例如：}

- `curl -s https://{domain}/robots.txt` 確認封鎖已移除
- Google Search Console → 網頁索引狀況，觀察 {N} 天後的變化
- Search Console 的 Generative AI 成效報告追蹤 AI 功能曝光
```

---

## 三、頁面報告 `pages/{slug}.md`

`{slug}` 為 URL 路徑去掉首尾 `/`、中間的 `/` 換成 `--`：`/` → `index`、`/zh/` → `zh`、`/zh/install` → `zh--install`。

```markdown
---
url: {完整 URL}
status: {待推送／待部署／觀察中／需決策／無需處理／已移除}
lastmod: {sitemap 現值}
last_pushed: {yyyy-MM-dd；未推送過留空}
updated: {本報告最後變更日}
---

# {頁面 title}

## 現況

| 項目 | 值 |
|---|---|
| title／description | |
| 狀態碼／canonical | |
| 入站連結／深度 | |
| GSC 點擊／曝光／平均排名 | {未取得寫「未取得」} |

## 待修項目

| 嚴重度 | 規則 | 檔案 | 現況 | 動作 | 依據 |
|---|---|---|---|---|---|

## 推送紀錄

| 日期 | 項目 | applied | 28 天後成效 |
|---|---|---|---|
```

`status` 依序判定：頁面已不存在 → 已移除；已套用但線上還沒更新 → 待部署；`last_pushed` 未滿 28 天 → 觀察中；有可直接套用的待修項目 → 待推送；待修項目都在等使用者決定 → 需決策；其餘 → 無需處理。

---

## 四、進度報告 `progress.md`

每個網域一份，就地更新；「執行紀錄」新的在上，只增不改。

```markdown
# {網域} SEO 進度

> 更新：{yyyy-MM-dd HH:mm}｜規劃：`plan/{ts}.md`｜執行結果：`applied/{ts}.md`

## 總覽

| 總頁數 | 待推送 | 待部署 | 觀察中 | 需決策 | 無需處理 | 已移除 |
|---|---|---|---|---|---|---|

- 今日額度：{已用}／{額度}
- 預估推送完成：約 {N} 天（待推送頁數 ÷ `ceil(7 日上限 ÷ 7)`，無條件進位；網站同時更新內容時會更久）
- 流量：{`status`}，近 7 日中位數 {值}，歷史最高 28 日水準 {值}
- 斷層：{無／自 {since} 起，基準 {baseline} → 近 3 日 {值}}；原因：{封鎖／網頁被移除（占下滑前曝光 N%）／未收錄／變動太積極（前 14 天更新 N% 頁面）／未定}；{暫停更新／照常}
- 過往斷層：{日期、基準、恢復日；無則寫「無」}
- 每日排程：{每天 HH:mm 處理並部署／每天 HH:mm 只更新報告／未開啟／尚未詢問}

## 待部署

| URL | 套用日 | 項目 |
|---|---|---|

## 接下來要推送

依 R23 順序列前 10 頁。

| URL | 最高嚴重度 | 項目 |
|---|---|---|

## 待你決定

| 項目 | 需確認什麼 | 首次列入 |
|---|---|---|

## 觀察期滿

| URL | 推送日 | 28 天前後成效 |
|---|---|---|

## 執行紀錄

| 日期 | 方式（手動／排程） | 推送頁數 | 剩餘待推送 | 備註（失敗原因、被權限擋下的動作） |
|---|---|---|---|---|
```

沒有 web surface 的網域資料夾省略頁面相關段落，只留全站項目、「待你決定」與「執行紀錄」。沒有內容的段落寫「無」。

---

## 撰寫規則

1. **每項動作都要有錨點**——實際檔案路徑與現況原文。指不到檔案的建議刪除
2. **每項動作都要有依據**——指向本次 research digest 或 knowledge_anchors 的條目編號
3. **禁止推測性語言**——「未來可能」「建議考慮」「或許可以」出現即重寫或刪除
4. **零項目是合法輸出**——某嚴重度無項目時寫「無」，不硬湊
5. **不承諾成效**——可寫「研究顯示 X」並標註來源，不寫「可提升 N% 流量」
6. **量測方式要可執行**——寫得出指令或具體介面路徑，寫不出就不寫

## 落檔規則

所有產出集中在 skill 層 `{skill_dir}/.doc/`（下稱 `{DOC}`），不寫入專案目錄：

```
{DOC}/
├── author.json                           # author_name（英文頁）／author_name_zh（中文頁）／author_url／same_as，R10 Person 必含清單，跨網域共用
├── research/{yyyy-MM-dd}.md              # Phase A，跨網域共用
└── {網域}/                               # 每個網域一個資料夾，子網域各自獨立
    ├── config.json                       # 含 last_analyzed／last_optimized／schedule
    ├── research/{yyyy-MM-dd}.md          # Phase B／C digest
    ├── progress.md                       # 網域進度報告，每次執行更新
    ├── schedule.log                      # 每日排程的執行輸出，有設定排程才有
    ├── pages/{slug}.md                   # 每個網頁一份，就地更新
    ├── plan/{yyyy-MM-dd_HH-mm}.md
    ├── applied/{yyyy-MM-dd_HH-mm}.md
    ├── analysis/gsc-daily.json           # 每日曝光全歷史，供 traffic_break.py
    └── analysis/                         # skill 外部產生的數據分析（GSC／GA4 等）與舊網址清單 legacy-{yyyy-MM-dd}.txt
```

| 項目 | 規則 |
|---|---|
| `{網域}` | 目標 hostname 的 `.` 換成 `-`：`https://example.com` → `example-com`、`https://docs.example.com` → `docs-example-com` |
| 網域來源 | 依序：使用者給的 URL → `robots.txt` 的 `Sitemap:`、既有 canonical、`wrangler.toml` → GitHub repo `homepageUrl`；有 web surface 卻都推不出 → 問使用者；無 web surface 的套件不問，用 `github-com-{owner}-{repo}` |
| 子網域 | 目標未指定子網域時只分析 apex 網域本身，不主動分析其子網域；要分析的子網域各自一個資料夾 |
| 一個專案多個網域 | 每個網域各寫一份 plan／applied，config 各自維護 |

**為何：** 報告散在各專案的 `.doc/` 時，無法跨站 review 最後分析日期；目標是 URL 而非本地專案時，也沒有 `{PROJECT_PATH}` 可以放。使用者 2026-10-23 指定此結構。
