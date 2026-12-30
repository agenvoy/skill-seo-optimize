# seo-optimize - 架構

最後更新：2026-12-30

> 返回 [README](./README.zh.md)

## 概覽

```mermaid
graph TB
    User[使用者或呼叫方<br/>/seo-optimize] --> Skill[SKILL.md<br/>流程協調]
    Skill --> Research[research_protocol.md<br/>Phase A / B / C]
    Research --> Web[網路搜尋 + WebFetch<br/>Tier 1 一手來源]
    Research <--> Anchors[knowledge_anchors.md<br/>立場快照 A1–A13]
    Research --> Trends[trends.py<br/>Google Trends 熱度]
    Skill --> Analyze[analyze_seo.py<br/>原始碼盤點]
    Skill --> Crawl[crawl_site.py<br/>線上爬取]
    Skill --> Data[GSC / GA4 / PageSpeed<br/>實測數據]
    Skill --> Ask[AskUserQuestion<br/>關鍵字 / 在地性 / AI 使用]
    Ask --> Store[(.doc/網域/<br/>config / research / analysis)]
    Data --> Store
    Analyze --> Rules[optimization_rules.md<br/>路由 + R1–R23]
    Crawl --> Rules
    Store --> Rules
    Research --> Rules
    Rules --> Reports[pages/slug.md<br/>每頁一份報告]
    Reports --> Batch[今日批次<br/>R23 額度與順序]
    Batch --> Plan[plan/ts.md]
    Plan --> Gate{使用者確認}
    Gate -->|確認| Apply[套用檔案變更]
    Apply --> Applied[applied/ts.md]
    Applied -->|pages/slug.md 狀態與 last_pushed| Reports
```

## Module: 研究協定

Phase A 取得近半年的 SEO／AEO／GEO 現況並追蹤標準狀態；Phase B 以競品與熱度為關鍵字設計提供證據；Phase C 依在地性與目標引擎補查。

```mermaid
graph TB
    subgraph PhaseA[Phase A：Step 1]
        Cache{research/ 有 24 小時內建立的報告} -->|是| Reuse[沿用報告]
        Cache -->|否| A1[A-1 十二組查詢並行]
        Cache -->|否| A2[A-2 五個一手來源實抓]
        Cache -->|否| A5[A-5 標準與提案追蹤<br/>IANA / IETF / llmstxt / MCP / auth.md]
        A1 --> Tier[A-3 來源分級 Tier 1–4]
        A2 --> Tier
        A5 --> Tier
        Tier --> Conflict[A-4 衝突處理]
        Conflict -->|與 Tier 1 一致| Actionable[可執行結論]
        Conflict -->|被 Tier 1 推翻| Myth[業界迷思欄]
    end
    subgraph PhaseB[Phase B：Step 2.5]
        Seed[seed 詞<br/>每語言 2–4 個] --> B1[B-1 搜尋第一頁]
        Seed --> B2[B-2 gh api 高星 repo]
        Seed --> B3[B-3 Hacker News]
        B1 --> B4[B-4 競品 ≥ 3<br/>中英各 ≥ 10 詞]
        B2 --> B4
        B4 --> B5[B-5 熱度量測]
    end
    subgraph PhaseC[Phase C：Step 3.5]
        Local[在地性 / 目標引擎] --> C1[追加查詢]
    end
    Anchors[knowledge_anchors.md] -->|偵測變動| Conflict
    Conflict -->|不符時就地更新| Anchors
    B5 --> Trends[trends.py]
    Actionable --> Report[research/date.md]
    Myth --> Report
    Report --> Digest[網域/research/date.md]
    B5 --> Digest
    C1 --> Digest
```

## Module: 分析器（analyze_seo.py）

只做機械盤點，把程式碼類型與可部署的 web surface 分開回報，不存在的 surface 回報為不存在。

```mermaid
graph TB
    subgraph Analyzer[analyze_seo.py]
        Iter[_iter_files<br/>略過 node_modules / dist 等] --> HTML[parse_html]
        Iter --> MD[parse_content]
        Iter --> Crawler[collect_crawler_directives]
        Iter --> APIs[scan_metadata_apis]
        HTML --> Meta[_collect_meta<br/>description / robots / OG / viewport / 驗證碼]
        HTML --> Links[_collect_links<br/>canonical / hreflang]
        HTML --> LD[_collect_jsonld<br/>類型 / dateModified / 解析失敗]
        LD --> Req[_check_required<br/>必填屬性缺漏]
        HTML --> CSR[csr_shell / data_nosnippet]
        Crawler --> Robots[_classify_robots_agents<br/>訓練型 / 檢索型]
        HTML --> Group[group_web_surfaces]
        FW[detect_web_framework] --> Type[detect_code_type]
        Pkg[collect_package_metadata<br/>npm / Go / PyPI / Packagist]
    end
    Root[PROJECT_PATH] --> Iter
    Root --> FW
    Root --> Pkg
    Schema[references/jsons/<br/>schema_required.json] --> Req
    Group --> Out[JSON 輸出]
    Type --> Out
    Robots --> Out
    APIs --> Out
    MD --> Out
    Pkg --> Out
```

```mermaid
classDiagram
    class PageInfo {
        path
        title / title_length
        description / description_length
        canonical / lang / robots_meta
        og / twitter
        jsonld_types / jsonld_invalid
        jsonld_date_modified
        jsonld_missing / jsonld_no_rich_result
        viewport / data_nosnippet
        site_verification / csr_shell
        hreflang / h1 / h2_count / word_count
    }
    class ContentInfo {
        path
        title / description / keywords
        has_frontmatter
        h1 / word_count
    }
    class CrawlerDirectives {
        robots_txt / robots_txt_agents
        robots_txt_blocked_training
        robots_txt_blocked_retrieval
        robots_txt_sitemaps
        sitemap_files / sitemap_generators
        llms_txt / manifest
    }
```

## Module: 線上爬取（crawl_site.py）

只爬單一 host，盤點原始碼看不到的線上狀態：導向、404 處理、舊網址與站內連結圖。

```mermaid
graph TB
    subgraph CrawlSite[crawl_site.py]
        Origin[origin] --> Robots[robots.txt]
        Robots --> Sitemaps[sitemap_urls<br/>其他 host 只計數]
        Sitemaps --> Pages[page<br/>16 執行緒並行]
        Sitemaps --> Comp[composition<br/>路徑前綴占比]
        Origin --> Probes[probes<br/>missing / http / index.html<br/>slash / .html 變體]
        Legacy[--legacy 舊網址清單] --> Hop[hop<br/>導向鏈]
        Pages --> Graph[link_graph<br/>失效 / 孤立 / 深度 / 導向 / 泛用錨文字]
        Origin --> Agent[agent_discovery<br/>Link header / api-catalog / auth.md / OAuth]
    end
    Git[git 歷史<br/>刪除或改名的頁面] --> Legacy
    Anchors[references/jsons/<br/>generic_anchors.json] --> Graph
    Probes --> R15[R15]
    Hop --> R15
    Comp --> R16[R16]
    Graph --> R20[R20]
    Agent --> R21[R21]
    Pages --> R6R19[R6 / R19]
```

## Module: 熱度量測（trends.py）

以同一個 anchor 串接多批 Google Trends 比較，讓跨批次的詞可直接比較。

```mermaid
graph LR
    subgraph TrendsPy[trends.py]
        Terms[詞清單] --> Batch[每批 anchor + 4 詞]
        Batch --> Explore[explore API<br/>取 TIMESERIES widget]
        Explore --> Multi[multiline API<br/>時間序列]
        Multi --> Win[avg / recent12w / recent4w]
        Win --> Scale[以第一批 anchor 換算尺度]
        Scale --> Rows[依 avg 排序]
    end
    Geo[--geo WW / TW] --> Batch
    Rows --> Out[JSON：geo → rows / errors]
    Out --> B5[Phase B-5 / Step 3.2]
```

## Module: 規則路由

依 `code_type`、`web_surfaces` 與 git remote 決定生效的規則組，並以禁止動作表過濾建議。

```mermaid
graph TB
    subgraph Routing[optimization_rules.md]
        In[分析結果] --> HasWeb{web_surfaces 非空}
        In --> IsPkg{code_type 為 library / cli}
        In --> IsGH{remote 為 github.com}
        HasWeb -->|是| Page[R1–R7 頁面層與爬蟲指令<br/>R11–R16 HTML / 索引 / AI 偏好 / favicon / 導向 / 範圍<br/>R19–R23 CWV / 連結 / agent 探索 / 可存取性 / 更新頻率]
        HasWeb -->|是且 GSC 可讀| GSC[R17 查詢承接<br/>R18 索引狀態]
        IsPkg -->|是| Pkg[R8 套件登錄頁]
        IsGH -->|是| GH[R9 repo description / topics / homepage]
        Page --> Entity[R10 實體一致性]
        Pkg --> Entity
        HasWeb -->|否且 IsPkg| NoWeb[告知無 web SEO surface]
        Entity --> Filter[禁止動作過濾]
        GSC --> Filter
        GH --> Filter
        Filter --> Severity[嚴重度分級<br/>Critical / High / Medium / Low / 過時參數]
    end
    Severity --> Plan[plan/ts.md]
```

## Module: 每日批次

每個網頁各有一份報告，每次執行只推送最合適的頁面，讓每天更新的網站不會一次變動大比例頁面。

```mermaid
graph TB
    subgraph Daily[R23 每日批次]
        Reports[pages/slug.md<br/>待推送] --> Eligible{觀察中或待使用者決策}
        Eligible -->|是| Wait[留在佇列]
        Eligible -->|否| Rank[今日本來就要更新 → 嚴重度 → GSC 曝光]
        Used[7 天內變動或推送的 URL] --> Quota[今日額度<br/>7 日合計低於 30%]
        Rank --> Pick[今日批次]
        Quota --> Pick
        Urgent[Critical / 內容錯誤 / 安全性 / 破壞性變更] -->|不受額度限制| Pick
    end
    Pick --> Plan[plan/ts.md]
    Plan -->|確認並套用| Observe[觀察 28 天]
    Observe --> Reports
```

## Module: 網域資料夾

只屬於單一網域的資訊集中在 `{skill_dir}/.doc/{網域}/`，通用規則檔不寫個別專案的決策。

```mermaid
graph TB
    subgraph Doc[skill_dir/.doc]
        Author[author.json<br/>作者名稱 / same_as]
        Shared[research/date.md<br/>Phase A 報告]
        subgraph Domain[網域資料夾]
            Config[config.json<br/>關鍵字 / 競品 / one_liner / decisions]
            Digest[research/date.md<br/>Phase B / C]
            PageReports[pages/slug.md<br/>頁面報告 / 狀態 / last_pushed]
            Plans[plan/ts.md]
            Applied[applied/ts.md]
            Analysis[analysis/<br/>gsc / ga4 / cwv / inspect / legacy]
        end
    end
    Plans -->|上次結論| Step2[Step 2 重驗]
    Applied -->|未套用 / 需人工後續| Step2
    PageReports -->|待推送頁面| Plans
    PageReports -->|last_pushed| Window{距今 ≥ 28 天}
    Window -->|是| Compare[前後同長度區間比較]
    Window -->|否| Hold[觀察期不足，不判成效]
    Author --> R10[R10 Person sameAs]
    Config --> R9[R9 one_liner]
```

## 資料流

```mermaid
sequenceDiagram
    participant U as 使用者
    participant S as SKILL.md
    participant R as 研究協定
    participant A as analyze_seo.py
    participant W as crawl_site.py
    participant T as trends.py
    participant D as .doc/網域
    participant P as 專案檔案
    U->>S: /seo-optimize [PATH] [--plan] [--reset]
    S->>R: Phase A（或沿用 24 小時內建立的報告）
    R-->>S: research/date.md（必要時更新 knowledge_anchors.md）
    S->>D: 讀上次 plan / applied / config
    S->>A: 盤點 PROJECT_PATH
    A-->>S: code_type / web_surfaces / pages ...
    opt 有部署網域
        S->>W: 爬取 origin + 舊網址清單
        W-->>S: probes / legacy / links / agent_discovery
        S->>S: GSC / URL Inspection / GA4 / PageSpeed
    end
    opt 需重做關鍵字
        S->>R: Phase B（B-1～B-4）
        R->>T: B-5 逐詞量熱度
        T-->>R: avg / recent12w / recent4w
        S->>U: 關鍵字、在地性、AI 使用
        U-->>S: 回答
        S->>T: Step 3.2 詞組重量
        S->>U: 熱度表篩選
        S->>D: 寫入 config.json
    end
    S->>R: Phase C 補研究
    S->>D: 每個網頁的 pages/slug.md
    S->>S: 依 R23 挑出今日批次
    S->>D: plan/ts.md（更新 last_analyzed）
    S->>U: 呈現規劃摘要
    alt --plan
        S-->>U: 結束
    else 使用者確認
        S->>P: 逐項套用（不執行 git 寫入）
        S->>U: gh repo edit 指令詢問
        S->>D: applied/ts.md（有套用才更新 last_optimized）
        S->>D: pages/slug.md（已推送頁面改為觀察中並記 last_pushed）
        S-->>U: 執行結果 + 本次發現的新規範
    end
```

## 狀態機

```mermaid
stateDiagram-v2
    [*] --> Research
    Research --> Analyze: 報告落檔或沿用
    Research --> Analyze: 網路不可用（明示使用快照日期）
    Analyze --> Competitors: 無 keyword_research / ≥ 90 天 / 熱度下滑 / --reset
    Analyze --> LoadConfig: 關鍵字仍有效
    Competitors --> Design
    Design --> Recheck
    Recheck --> Design: 使用者改詞
    Recheck --> TargetedResearch: 通過篩選
    LoadConfig --> TargetedResearch
    TargetedResearch --> PageReports
    PageReports --> DailyBatch: 額度內依序挑選待推送頁面
    DailyBatch --> Plan
    Plan --> [*]: --plan
    Plan --> AwaitConfirm
    AwaitConfirm --> Apply: 使用者確認
    AwaitConfirm --> [*]: 使用者否決
    Apply --> Verify
    Verify --> [*]
```
