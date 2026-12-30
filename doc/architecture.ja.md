# seo-optimize - アーキテクチャ

最終更新: 2026-12-30

> [README](./README.ja.md) に戻る

## 概要

```mermaid
graph TB
    User[ユーザーまたは呼び出し元<br/>/seo-optimize] --> Skill[SKILL.md<br/>オーケストレーション]
    Skill --> Research[research_protocol.md<br/>Phase A / B / C]
    Research --> Web[Web 検索 + WebFetch<br/>Tier 1 一次情報]
    Research <--> Anchors[knowledge_anchors.md<br/>立場スナップショット A1–A13]
    Research --> Trends[trends.py<br/>Google Trends ヒート]
    Skill --> Analyze[analyze_seo.py<br/>ソース棚卸し]
    Skill --> Crawl[crawl_site.py<br/>ライブクロール]
    Skill --> Data[GSC / GA4 / PageSpeed<br/>フィールドデータ]
    Skill --> Ask[AskUserQuestion<br/>キーワード / 地域性 / AI 利用]
    Ask --> Store[(.doc/domain/<br/>config / research / analysis)]
    Data --> Store
    Analyze --> Rules[optimization_rules.md<br/>ルーティング + R1–R23]
    Crawl --> Rules
    Store --> Rules
    Research --> Rules
    Rules --> Reports[pages/slug.md<br/>1ページ1レポート]
    Reports --> Batch[日次バッチ<br/>R23 の上限と順序]
    Batch --> Plan[plan/ts.md]
    Plan --> Gate{ユーザー確認}
    Gate -->|確認済み| Apply[ファイル変更を適用]
    Apply --> Applied[applied/ts.md]
    Applied -->|pages/slug.md の状態と last_pushed| Reports
```

## Module: リサーチプロトコル

Phase A は直近半年間の SEO / AEO / GEO の状況を取得して標準を追跡し、Phase B はキーワード設計のための競合・ヒート根拠を提供し、Phase C は地域性と対象エンジンに応じてクエリを追加します。

```mermaid
graph TB
    subgraph PhaseA[Phase A: Step 1]
        Cache{research/ に24時間以内に作成されたレポートがあるか} -->|はい| Reuse[レポートを再利用]
        Cache -->|いいえ| A1[A-1 12個の並列クエリ]
        Cache -->|いいえ| A2[A-2 5つの一次情報をライブ取得]
        Cache -->|いいえ| A5[A-5 標準追跡<br/>IANA / IETF / llmstxt / MCP / auth.md]
        A1 --> Tier[A-3 ソース階層 1–4]
        A2 --> Tier
        A5 --> Tier
        Tier --> Conflict[A-4 競合処理]
        Conflict -->|Tier 1 と一致| Actionable[実行可能な結論]
        Conflict -->|Tier 1 により否定| Myth[業界迷信欄]
    end
    subgraph PhaseB[Phase B: Step 2.5]
        Seed[シード語<br/>言語ごとに 2–4 語] --> B1[B-1 検索結果 1 ページ目]
        Seed --> B2[B-2 gh api 高スターリポ]
        Seed --> B3[B-3 Hacker News]
        B1 --> B4[B-4 競合3つ以上<br/>各言語10語以上]
        B2 --> B4
        B4 --> B5[B-5 ヒート測定]
    end
    subgraph PhaseC[Phase C: Step 3.5]
        Local[地域性 / 対象エンジン] --> C1[追加クエリ]
    end
    Anchors[knowledge_anchors.md] -->|変更検出| Conflict
    Conflict -->|不一致時にその場で書き換え| Anchors
    B5 --> Trends[trends.py]
    Actionable --> Report[research/date.md]
    Myth --> Report
    Report --> Digest[domain/research/date.md]
    B5 --> Digest
    C1 --> Digest
```

## Module: アナライザー（analyze_seo.py）

機械的な棚卸しのみを行い、コード種別とデプロイ可能な Web サーフェスを個別に報告し、存在しないサーフェスは未存在として報告します。

```mermaid
graph TB
    subgraph Analyzer[analyze_seo.py]
        Iter[_iter_files<br/>node_modules / dist 等をスキップ] --> HTML[parse_html]
        Iter --> MD[parse_content]
        Iter --> Crawler[collect_crawler_directives]
        Iter --> APIs[scan_metadata_apis]
        HTML --> Meta[_collect_meta<br/>description / robots / OG / viewport / verification]
        HTML --> Links[_collect_links<br/>canonical / hreflang]
        HTML --> LD[_collect_jsonld<br/>種別 / dateModified / パース失敗]
        LD --> Req[_check_required<br/>必須プロパティ欠落]
        HTML --> CSR[csr_shell / data_nosnippet]
        Crawler --> Robots[_classify_robots_agents<br/>学習 / 検索]
        HTML --> Group[group_web_surfaces]
        FW[detect_web_framework] --> Type[detect_code_type]
        Pkg[collect_package_metadata<br/>npm / Go / PyPI / Packagist]
    end
    Root[PROJECT_PATH] --> Iter
    Root --> FW
    Root --> Pkg
    Schema[references/jsons/<br/>schema_required.json] --> Req
    Group --> Out[JSON 出力]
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

## Module: ライブクロール（crawl_site.py）

単一ホストをクロールし、ソースコードからは見えないリダイレクト、404 処理、旧 URL、内部リンクグラフなどのライブ状態を取得します。

```mermaid
graph TB
    subgraph CrawlSite[crawl_site.py]
        Origin[origin] --> Robots[robots.txt]
        Robots --> Sitemaps[sitemap_urls<br/>他ホストはカウントのみ]
        Sitemaps --> Pages[page<br/>16 並列ワーカー]
        Sitemaps --> Comp[composition<br/>パスプレフィックス割合]
        Origin --> Probes[probes<br/>missing / http / index.html<br/>slash / .html 変種]
        Legacy[--legacy URL リスト] --> Hop[hop<br/>リダイレクトチェーン]
        Pages --> Graph[link_graph<br/>リンク切れ / 孤立 / 深さ / リダイレクト / 汎用アンカー]
        Origin --> Agent[agent_discovery<br/>Link ヘッダ / api-catalog / auth.md / OAuth]
    end
    Git[git 履歴<br/>削除またはリネームされたページ] --> Legacy
    Anchors[references/jsons/<br/>generic_anchors.json] --> Graph
    Probes --> R15[R15]
    Hop --> R15
    Comp --> R16[R16]
    Graph --> R20[R20]
    Agent --> R21[R21]
    Pages --> R6R19[R6 / R19]
```

## Module: ヒート測定（trends.py）

単一のアンカーを介して複数の Google Trends 比較を連結し、異なるバッチの語句同士を比較可能に保ちます。

```mermaid
graph LR
    subgraph TrendsPy[trends.py]
        Terms[語句リスト] --> Batch[バッチ毎にアンカー + 4 語]
        Batch --> Explore[explore API<br/>TIMESERIES ウィジェット]
        Explore --> Multi[multiline API<br/>時系列]
        Multi --> Win[avg / recent12w / recent4w]
        Win --> Scale[最初のバッチのアンカーへ再換算]
        Scale --> Rows[avg 順でソート]
    end
    Geo[--geo WW / TW] --> Batch
    Rows --> Out[JSON: geo → rows / errors]
    Out --> B5[Phase B-5 / Step 3.2]
```

## Module: ルールルーティング

`code_type`、`web_surfaces`、git リモートにより有効なルールグループを選択し、禁止事項テーブルがすべての提案をフィルタします。

```mermaid
graph TB
    subgraph Routing[optimization_rules.md]
        In[分析結果] --> HasWeb{web_surfaces が空でない}
        In --> IsPkg{code_type が library / cli}
        In --> IsGH{github.com のリモート}
        HasWeb -->|はい| Page[R1–R7 ページ層とクローラ指示<br/>R11–R16 HTML / インデックス / AI 設定 / favicon / リダイレクト / 範囲<br/>R19–R23 CWV / リンク / エージェント探索 / アクセシビリティ / 更新頻度]
        HasWeb -->|はい かつ GSC 可読| GSC[R17 クエリ所有権<br/>R18 インデックス状態]
        IsPkg -->|はい| Pkg[R8 レジストリページ]
        IsGH -->|はい| GH[R9 リポ description / topics / homepage]
        Page --> Entity[R10 エンティティ整合性]
        Pkg --> Entity
        HasWeb -->|いいえ かつ IsPkg| NoWeb[Web SEO サーフェスなしを報告]
        Entity --> Filter[禁止事項フィルタ]
        GSC --> Filter
        GH --> Filter
        Filter --> Severity[重要度<br/>Critical / High / Medium / Low / Obsolete]
    end
    Severity --> Plan[plan/ts.md]
```

## Module: 日次バッチ

ページごとにレポートを持ち、1回の実行では最適なページだけを反映するため、毎日更新されるサイトでも大きな割合のページが一度に変わることはありません。

```mermaid
graph TB
    subgraph Daily[R23 日次バッチ]
        Reports[pages/slug.md<br/>反映待ち] --> Eligible{観察中または要ユーザー判断}
        Eligible -->|はい| Wait[キューに残す]
        Eligible -->|いいえ| Rank[当日更新予定 → 重要度 → GSC 表示回数]
        Used[7日以内に変更または反映した URL] --> Quota[当日の上限<br/>7日合計を 30% 未満に維持]
        Rank --> Pick[日次バッチ]
        Quota --> Pick
        Urgent[Critical / 内容の誤り / セキュリティ / 破壊的変更] -->|上限の対象外| Pick
    end
    Pick --> Plan[plan/ts.md]
    Plan -->|確認して適用| Observe[28日間観察]
    Observe --> Reports
```

## Module: ドメインストア

1つのドメインに属する情報は `{skill_dir}/.doc/{domain}/` に保存され、共通のルールファイルにはプロジェクト固有の決定を持たせません。

```mermaid
graph TB
    subgraph Doc[skill_dir/.doc]
        Author[author.json<br/>著者名 / same_as]
        Shared[research/date.md<br/>Phase A レポート]
        subgraph Domain[ドメインフォルダ]
            Config[config.json<br/>キーワード / 競合 / one_liner / decisions]
            Digest[research/date.md<br/>Phase B / C]
            PageReports[pages/slug.md<br/>ページレポート / 状態 / last_pushed]
            Plans[plan/ts.md]
            Applied[applied/ts.md]
            Analysis[analysis/<br/>gsc / ga4 / cwv / inspect / legacy]
        end
    end
    Plans -->|前回の結論| Step2[Step 2 再確認]
    Applied -->|未適用 / 要手動対応| Step2
    PageReports -->|反映待ちページ| Plans
    PageReports -->|last_pushed| Window{28日以上経過}
    Window -->|はい| Compare[前後同期間を比較]
    Window -->|いいえ| Hold[観察期間が短いため判定保留]
    Author --> R10[R10 Person sameAs]
    Config --> R9[R9 one_liner]
```

## データフロー

```mermaid
sequenceDiagram
    participant U as ユーザー
    participant S as SKILL.md
    participant R as リサーチプロトコル
    participant A as analyze_seo.py
    participant W as crawl_site.py
    participant T as trends.py
    participant D as .doc/domain
    participant P as プロジェクトファイル
    U->>S: /seo-optimize [PATH] [--plan] [--reset]
    S->>R: Phase A（または24時間以内に作成されたレポートを再利用）
    R-->>S: research/date.md（必要に応じ knowledge_anchors.md 更新）
    S->>D: 前回の plan / applied / config を読み込み
    S->>A: PROJECT_PATH を棚卸し
    A-->>S: code_type / web_surfaces / pages ...
    opt デプロイ済みドメインあり
        S->>W: origin と旧 URL リストをクロール
        W-->>S: probes / legacy / links / agent_discovery
        S->>S: GSC / URL Inspection / GA4 / PageSpeed
    end
    opt キーワード再設計が必要
        S->>R: Phase B（B-1～B-4）
        R->>T: B-5 語句別ヒート測定
        T-->>R: avg / recent12w / recent4w
        S->>U: キーワード、地域性、AI 利用
        U-->>S: 回答
        S->>T: Step 3.2 フレーズ再測定
        S->>U: 絞り込み用ヒートテーブル
        S->>D: config.json 書き込み
    end
    S->>R: Phase C 補完リサーチ
    S->>D: 全ページの pages/slug.md
    S->>S: R23 に従い日次バッチを選定
    S->>D: plan/ts.md（last_analyzed 更新）
    S->>U: 計画サマリーを提示
    alt --plan
        S-->>U: 停止
    else ユーザー確認
        S->>P: 1項目ずつ適用（git 書き込みなし）
        S->>U: gh repo edit 前に確認
        S->>D: applied/ts.md（適用あり時のみ last_optimized 更新）
        S->>D: pages/slug.md（反映済みページを観察中にし last_pushed を記録）
        S-->>U: 結果 + 新規発見ルール
    end
```

## 状態遷移

```mermaid
stateDiagram-v2
    [*] --> Research
    Research --> Analyze: レポート保存または再利用
    Research --> Analyze: オフライン（スナップショット日明示）
    Analyze --> Competitors: keyword_research なし / 90日以上 / ヒート低下 / --reset
    Analyze --> LoadConfig: キーワード有効
    Competitors --> Design
    Design --> Recheck
    Recheck --> Design: ユーザーが語句を変更
    Recheck --> TargetedResearch: 絞り込み通過
    LoadConfig --> TargetedResearch
    TargetedResearch --> PageReports
    PageReports --> DailyBatch: 上限内で反映待ちページを順に選定
    DailyBatch --> Plan
    Plan --> [*]: --plan
    Plan --> AwaitConfirm
    AwaitConfirm --> Apply: ユーザー確認
    AwaitConfirm --> [*]: ユーザー拒否
    Apply --> Verify
    Verify --> [*]
```
