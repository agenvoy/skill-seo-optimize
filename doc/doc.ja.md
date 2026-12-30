# seo-optimize - ドキュメント

最終更新: 2026-12-30

> [README](./README.ja.md) に戻る

## 前提条件

- `SKILL.md` スキルを読み込み、シェルコマンドを実行できるエージェントハーネス
- ハーネス内の Web 検索、WebFetch、対話式選択ツール（`AskUserQuestion` など）
- Python 3.10 以上（3本のスクリプトはすべて標準ライブラリのみ使用）
- 外部ネットワークアクセス（Step 1 リサーチ、Phase B 競合リサーチ、ライブクロール、Google Trends はすべて実際のリクエストを送信）
- 認証済みの `gh` CLI（Phase B-2 は `gh api` で高スターリポジトリを検索、R9 は `gh repo view` で現状を取得し、ユーザー同意後に `gh repo edit` を実行）
- オプション: ハーネス内の読み取り専用 Search Console および GA4 ツール（GSC 棚卸し、URL Inspection、R17、R18、コンバージョン分析を有効化）

ネットワークが利用できない場合、スキルはサイレントに再利用せず、`knowledge_anchors.md` のスナップショット日付に依拠していることを明示します。

## インストール

`<skills-dir>` はハーネスがスキャンするスキルディレクトリです。

### GitHub からクローン

```bash
git clone https://github.com/agenvoy/skill-seo-optimize.git \
    <skills-dir>/seo-optimize
```

### インストールの確認

```bash
ls <skills-dir>/seo-optimize/SKILL.md
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py . > /dev/null && echo ok
```

ハーネスから `/seo-optimize` で呼び出します。

## 設定

すべての出力はスキルレベルの `{skill_dir}/.doc/` にドメインごとのフォルダとして保存され、プロジェクト内には何も書き込まれません。

### 出力レイアウト

```
{skill_dir}/.doc/
├── author.json                     # 著者名と same_as、ドメイン間で共有
├── research/{yyyy-MM-dd}.md        # Phase A レポート、作成から24時間以内は再利用
└── {domain}/
    ├── config.json                 # キーワード、競合、one_liner、decisions、last_analyzed / last_optimized
    ├── research/{yyyy-MM-dd}.md    # Phase B / C ダイジェスト
    ├── pages/{slug}.md             # 1ページ1件: 状態、修正待ち項目、反映履歴
    ├── plan/{yyyy-MM-dd_HH-mm}.md
    ├── applied/{yyyy-MM-dd_HH-mm}.md
    └── analysis/                   # GSC / GA4 / CWV / URL Inspection 要約と旧 URL リスト
```

| 項目 | ルール |
|------|------|
| `{domain}` | ホスト名の `.` を `-` に置換: `https://docs.example.com` → `docs-example-com` |
| ドメイン取得元 | ユーザー指定 URL → `robots.txt` の `Sitemap:`、既存 canonical、`wrangler.toml` → GitHub リポ `homepageUrl`。Web サーフェスがあるのに解決できない場合は確認 |
| Web サーフェスなしのパッケージ | 確認なし、フォルダ名は `github-com-{owner}-{repo}` |
| サブドメイン | 指定がなければ apex ドメインのみ、各サブドメインは個別のフォルダを保持 |

### 著者プロファイル（`author.json`）

R10 Person ノードに必須の `sameAs` リスト。未存在時に1回だけ確認して書き込まれます。

```json
{
  "author_name": "Jane Doe (王小明)",
  "author_name_zh": "王小明 (Jane Doe)",
  "author_url": "https://example.com/",
  "same_as": ["https://example.com/", "https://github.com/janedoe"]
}
```

### ドメインターゲット設定（`config.json`）

Step 3 で競合とヒートからキーワードを設計して確認した後に書き込まれます。次回以降の実行では読み込んで1行で再確認し、`--reset` でクリアして再設計します。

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
  "decisions": [{"item": "title", "value": "Name and role only, no project names", "since": "2026-10-27"}],
  "one_liner": {
    "en": "A Go task scheduler with cron syntax, dependency chains, and fsnotify hot reload",
    "zh": "Go 任務排程器，支援 cron 語法、任務相依鏈與 fsnotify 熱重載"
  }
}
```

| フィールド | 取得元 | 説明 |
|-------|--------|-------------|
| `primary_keywords` / `secondary_keywords` | Step 3 プロンプト | 候補はソース内の機能、Phase B の2ソース以上、B-5 ヒートデータが必要。検索需要のない語は除外 |
| `locales` | 実際の言語バージョン | 存在する言語バージョンから設定 |
| `locale_policy` | 固定値 | `per-language-full`: すべての言語を同等比重で完全に最適化 |
| `engines` | 固定値 | Google 検索、AI Overviews および AI Mode、ChatGPT、Perplexity、Claude |
| `has_physical_location` | プロンプト | `true` で `LocalBusiness` スキーマと GBP アドバイスを発火 |
| `domain` | ドメイン取得元ルール | Web サーフェスのないパッケージでは省略 |
| `keyword_research` | Phase B 実行日 | 90日以上経過で Phase B を再実行 |
| `keyword_volume` | Step 3.2 | 主要キーワードごとのアンカー、geo、測定値。`recent4w` が記録値の 50% 未満に低下すると Phase B を再実行 |
| `competitors` | B-4 | デプロイ種別が `same` または `opposite` として記録された競合 |
| `decisions` | ユーザーまたは呼び出し元の指示 | 確定済みのサイト方針。Step 3 では再質問せず、計画もこれと競合しない |
| `one_liner` | Step 4（R9 経由） | README 概要文、GitHub リポ description、topics の単一ソース |
| `ai_usage` | プロンプト（R13） | AI 学習、AI ライブ入力、検索利用の許可または拒否 |
| `last_analyzed` / `last_optimized` | Step 4 / Step 6 | ドメイン横断レビューに使用。28日間の観察期間は `pages/{slug}.md` の `last_pushed` からページごとに計算 |

### 固定デフォルト（質問なし）

| 項目 | 固定値 | 影響 |
|------|-------------|--------|
| 地域 / 言語 | 各言語バージョンを完全に最適化 | 各言語が独自の title、description、JSON-LD、`og:locale` を記述。`en` のヒートは世界全体、`zh` は台湾で測定 |
| 対象エンジン | すべて | OAI-SearchBot は HTML のみのパーサーであるため「初期 HTML に主要コンテンツが存在すること」が常に最優先となり、CSR のみのサイトは Critical |

## 使い方

### 基本

```bash
/seo-optimize
```

カレントディレクトリに対して全フローを実行します: リサーチ → 分析 → 競合 → キーワード設計 → ヒート再確認 → ターゲットリサーチ → ページレポート → 日次バッチ → 計画 → 確認 → 適用 → 検証。

### 計画のみ

```bash
/seo-optimize --plan
```

Step 4 で停止し、プロジェクトファイルには触れず `{skill_dir}/.doc/{domain}/plan/{yyyy-MM-dd_HH-mm}.md` と `pages/` のページレポートを出力します。

### プロジェクト指定とリセット

```bash
/seo-optimize ./my-site --reset
```

ドメインの `config.json` をクリアし、Phase B を再実行してキーワードを再設計します。`domain` や `ai_usage` などの既存フィールドは再質問せず保持されます。

### 別フローからの呼び出し

```bash
/seo-optimize /path/to/project
```

呼び出し元ではなく Step 2 の検出結果がスコープを決定します。`github.com` の `origin` は常に R9 をチェックし、空でない `web_surfaces` はページ層とクローラ指示をチェックし、`library` / `cli` の `code_type` は R8 と R10 をチェックします。呼び出し元が生成すると宣言したファイルは検査のみで編集せず、修正項目には「呼び出し元へ引き渡し」と記録します。呼び出し元も、計画の日次バッチとサイト全体の項目だけを適用します。

### アナライザーの手動実行

```bash
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py ./my-site \
    | jq '{code_type, web_surfaces, crawler_directives}'
```

パスが存在しない場合は `{"error": "Path does not exist: ..."}` を出力し、引数なしの場合は使い方を表示して終了コード `1` で終了します。

### ライブサイトのクロール

```bash
git log --diff-filter=D --name-only --format= -- 'public/*.html' \
    | sed 's#^public/##' > legacy.txt
python3 -I <skills-dir>/seo-optimize/scripts/crawl_site.py https://example.com \
    --legacy legacy.txt --limit 500 \
    | jq '{status_counts, probes, legacy, broken: .links.broken_links}'
```

`http://` / `https://` で始まらない origin は `[Invalid] origin: ...` を出力して終了コード `1` で終了し、読み込めない旧 URL リストは `[Not found] legacy: ...` を出力します。

### キーワードヒートの測定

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

各バッチは最大4語＋アンカーを保持し、バッチ間はアンカーを介して同一スケールへ再換算されます。レート制限されたバッチは `errors` に記録され、残りの処理は継続します。

## CLI リファレンス

### スラッシュコマンドパラメータ

| パラメータ | デフォルト | 説明 |
|-----------|---------|-------------|
| `PROJECT_PATH` | カレントディレクトリ | プロジェクトルート |
| `--plan` | — | 計画のみ生成し、ファイルは変更しない |
| `--reset` | — | `{skill_dir}/.doc/{domain}/config.json` をクリアしてキーワードを再設計 |

### スクリプト

| スクリプト | 構文 | 説明 |
|--------|--------|-------------|
| `analyze_seo.py` | `analyze_seo.py <project_path>` | ローカルソース棚卸しを JSON で出力 |
| `crawl_site.py` | `crawl_site.py <origin> [--legacy FILE] [--limit N]` | 単一ホストをクロール、`--limit` のデフォルトは `2000` |
| `trends.py` | `trends.py --anchor TERM [--geo G1,G2] [--time T] [--hl HL] TERM...` | Google Trends 相対ヒート、`--geo` デフォルト `US`（世界は `WW`）、`--time` は `today 12-m`、`--hl` は `en-US` |

### ワークフロー

| Step | 名称 | 出力 / 動作 |
|------|------|-------------------|
| 1 | リサーチ | 24時間以内に作成されたレポートを再利用。なければ Phase A: A-1 12クエリ、A-2 5つの一次情報ライブ取得、A-5 標準追跡。必要時に `knowledge_anchors.md` を更新 |
| 2 | 分析 | 前回の plan / applied を読み込み、`analyze_seo.py` で棚卸し。デプロイ済みドメインがあれば `crawl_site.py`、PageSpeed Insights、GSC / URL Inspection / GA4 を実行し、対象を調べて Step 1 レポートと照合 |
| 2.5 | 競合 | Phase B: B-1 検索1ページ目、B-2 GitHub 高スターリポ、B-3 Hacker News、B-4 競合語彙、B-5 ヒート |
| 3 | 設計 | ヒート × 競合重複 × ソース機能から候補を設計し、キーワード・地域性・AI 利用を確認 |
| 3.2 | 再確認 | title / description / H1 向けフレーズを再測定し、ユーザーが絞り込み |
| 3.5 | 補完リサーチ | Phase C: 地域性と対象エンジン別の追加クエリ |
| 4 | 計画 | `CHANGELOG.md` の破壊的変更と R1–R23 を照合し、ページごとにレポートを作成または更新して日次バッチを選び、計画を書き出して提示し確認を待機 |
| 5 | 適用 | リストに記載され拒否されていない項目のみ、日次バッチのページとサイト全体の項目に限って適用 |
| 6 | 検証 | applied レポートと自己チェックリストを作成し、反映済みページを観察中に変更。応答の末尾に「今回発見された新規範」を出力 |

### リサーチソースの階層

| Tier | ソース | 信頼度 |
|------|--------|-------|
| 1 | `developers.google.com/search`、Search Central Blog、`web.dev`、OpenAI / Anthropic / Perplexity クローラ文書、`schema.org` | 最高、他のすべての階層を上書き |
| 2 | SE Ranking / Ahrefs / Semrush / Whitespark データ調査、GEO 論文 | 高、サンプル数と日付が必須 |
| 3 | Search Engine Land、Search Engine Journal、記名コンサルタント | 中、補足のみ |
| 4 | AEO / GEO SaaS ベンダーガイド | デフォルト不採用（利益相反） |

### 標準追跡（A-5）

| ソース | 追跡内容 |
|--------|---------|
| IANA well-known URIs レジストリ | 新規 AI / agent / MCP サフィックスとステータス変更 |
| IETF aipref、webbotauth | ドラフト版数、WGLC、RFC 進捗 |
| llmstxt.org、Cloudflare Content Signals | 仕様バージョンと構文 |
| MCP Server Card、auth.md、Cloudflare Agent Readiness | well-known パス、必須エンドポイント、チェック項目 |
| Google / OpenAI / Anthropic クローラページ、Bing Webmaster Blog | `Content-Usage`、Content-Signal、TDMRep、llms.txt のサポート宣言 |

### アナライザー出力 JSON（`analyze_seo.py`）

| フィールド | 説明 |
|-------|-------------|
| `code_type` | `library` / `cli` / `web-app` / `docs-site` / `static-site` / `unknown` |
| `web_surfaces` | `public` / `dist` / `docs` などでグループ化されたデプロイ可能サイト（`root`、`page_count`、`has_index`、`kind`） |
| `web_framework` | 設定ファイルから検出: `next`、`astro`、`nuxt`、`sveltekit`、`docusaurus`、`mkdocs`、`hugo`、`jekyll`、`vitepress`、`gatsby`、`remix`、`vite` |
| `deploy_targets` | ルートにあるデプロイ設定（`wrangler.toml`、`vercel.json`、`netlify.toml`、`Dockerfile` など） |
| `git_remote` | `.git/config` 内の最初のリモート URL |
| `package_metadata` | npm / Go module / PyPI / Packagist の name、description、keywords |
| `crawler_directives` | robots.txt、user-agent、ブロックされた学習・検索ボット、`Sitemap:` ディレクティブ、sitemap ファイルと生成器、llms.txt、manifest |
| `metadata_apis` | メタデータ記述箇所（Next `metadata`、`useSeoMeta`、`useHead`、`<svelte:head>`、Helmet、インライン JSON-LD、hreflang）および IndexNow 呼び出し |
| `pages` | HTML ページ毎: title と表示幅、description と表示幅、canonical、lang、robots、OG、Twitter、JSON-LD 種別 / パース失敗 / `dateModified` / `jsonld_missing` / `jsonld_no_rich_result`、`viewport`、`data_nosnippet`、`site_verification`、`csr_shell`、hreflang、h1、h2 数、語数（上限 200） |
| `contents` | Markdown ファイル毎: frontmatter の title / description / keywords、h1、語数（上限 200） |

title と description の長さは表示幅（CJK および全角文字は 2、その他は 1）で計算されます。`jsonld_missing` は `references/jsons/schema_required.json` の Google リッチリザルト必須プロパティに従い、`csr_shell` は空の SPA マウントポイントのみで50語未満の場合に `true` となります。

### クローラ出力 JSON（`crawl_site.py`）

| フィールド | 説明 |
|-------|-------------|
| `robots_txt`、`sitemaps`、`sitemap_url_count` | robots.txt のステータスと本文、sitemap ソースと URL 数 |
| `foreign_hosts_in_sitemaps` | インデックス内の他ホスト sitemap（カウントのみでクロール対象外） |
| `status_counts` | HTTP ステータスごとのページ数 |
| `composition` | パスプレフィックスごとの sitemap URL 割合（上位 10） |
| `probes` | `missing_page`、`http_root`、`index_html`、`slash_variant`、`html_variant` のリダイレクトチェーン |
| `legacy` | 各旧 URL のリダイレクトチェーン |
| `links` | 内部リンクグラフ: リンク切れ、孤立ページ、深さ 4 以上、リダイレクト先へのリンク、汎用アンカー（`references/jsons/generic_anchors.json`）、被リンク分布 |
| `agent_discovery` | トップページ Link ヘッダ、`/.well-known/api-catalog`、`/auth.md`、OAuth メタデータ、`/openapi.json` |
| `pages` | ページ毎の `<head>` 棚卸し（`viewport`、`jsonld_missing`、`depth`、`inlinks` を含む） |

### ルールルーティング

| 状況 | 有効ルール |
|-----------|--------------|
| `web_surfaces` が空でない | R1–R7、R10–R23 |
| `code_type` が `library` または `cli` | R8、R10 |
| `git remote` が `github.com` | `code_type` や Web サーフェスの有無に関わらず R9 |
| 両方該当 | すべて（双方で一貫した説明とキーワードを維持） |
| Web サーフェスのない `library` / `cli` | Web SEO サーフェスなしを報告、R8 と R10 のみ（GitHub 上では R9 も実施） |

### ルール一覧

| ルール | 対象 | 発火条件 |
|------|-------|---------|
| R1 | Title | 空、表示幅 > 60、重複、主要キーワード欠落、ページ内容と不一致、GSC インテントギャップ。定義ページは疑問文可 |
| R2 | Meta description | 欠落、表示幅 > 160、サイト全体で重複、title と同一、ページにない内容を記述 |
| R3 | Canonical / robots meta / lang / hreflang | canonical の欠落または誤り、`lang` 欠落、誤った `noindex`、hreflang の欠落または非相互参照 |
| R4 | Open Graph / Twitter Card | `og:title` / `og:description` / `og:image` / `og:url` のいずれかが欠落 |
| R5 | 見出し階層 | h1 数 ≠ 1、h1 と title の乖離、長文ページに h2 なし、メインコンテンツとナビゲーションの区別不可 |
| R6 | JSON-LD | コンテンツがスキーマに一致するのに未マークアップ、パース失敗、必須プロパティ欠落、`dateModified` 欠落 |
| R7 | robots.txt / sitemap / llms.txt | 検索ボットのブロック、sitemap 欠落または不一致、llms.txt のない Web サーフェス |
| R8 | パッケージレジストリページ | 空の description またはキーワード欠落、空の keywords |
| R9 | GitHub リポと README | `one_liner` と同期していない description、topics、homepage |
| R10 | エンティティ整合性 | プロジェクト名・著者名の不統一、Person `sameAs` に `author.json` の項目が欠落 |
| R11 | 初期 HTML | `csr_shell` が `true` |
| R12 | インデックス送信と計測 | GSC / Bing Webmaster Tools 未認証、IndexNow のないデプロイパイプライン |
| R13 | AI 利用設定 | 実装可能な A12 メカニズムが未宣言または古い構文 |
| R14 | Favicon | 欠落、1:1 でない、48x48 未満、または SVG のみ |
| R15 | URL 移行とリダイレクト | 存在しないパスが 3xx を返す、多段または 302 / 307、旧 URL がホームへリダイレクト |
| R16 | インデックス範囲 | 非主要プレフィックスが sitemap の 30% 以上、薄いテンプレート、インデックス可能な UGC ページ |
| R17 | クエリ所有権 | 1クエリのインプレッションの 20% 以上を2つ以上の URL がそれぞれ獲得 |
| R18 | インデックス状態 | URL Inspection で未インデックス、Google 選定 canonical の不一致、ブロック、`lastmod` より前のクロール |
| R19 | Core Web Vitals とモバイル | CrUX LCP / INP / CLS p75 がしきい値超過、viewport 欠落 |
| R20 | 内部リンク | リンク切れ、孤立ページ、深い階層、リダイレクトへのリンク、汎用アンカー |
| R21 | エージェント探索 | 存在しないリソースを指す、または実 API / OAuth と一致しない Link ヘッダ、API Catalog、auth.md |
| R22 | エージェントのアクセシビリティ | 名前のないボタン、リンク、画像 |
| R23 | 更新範囲と頻度 | サイト全体で共有するバージョン文字列、バージョン別の複製ページ、直近7日の `lastmod` を持つ URL が 30% 以上、`ETag` のない HTML。日次バッチは毎回適用 |

### 日次バッチ

| 項目 | ルール |
|------|------|
| 7日間の上限 | `max(1, ceil(N × 0.3) − 1)`、N は sitemap 内の該当ホストの URL 数 |
| 当日の上限 | `min(ceil(7日間の上限 ÷ 7), 7日間の上限 − 直近7日に変更または反映した URL 数)`、下限は 0 |
| 選定順 | 当日更新予定のページ → 重要度が高いもの → GSC 表示回数が多いもの |
| 対象外 | 反映から28日未満、要ユーザー判断、削除済みのページ |
| 上限の例外 | Critical 項目、内容の誤り、セキュリティ、破壊的変更 |
| 日付 | バッチ内で可視本文が変わったページだけ日付と `lastmod` を更新し、IndexNow に送信 |

**トラフィック冷却のリスク:** 短期間に多数のページの `lastmod` と日付を変更すると、サイト全体のトラフィックが一時的に冷え込む可能性があります。これはユーザーの観察であり、Google が明文化したルールではありません。Google が述べているのは、大きな変更の再クロール中に順位が変動し得ること、`lastmod` は正確だと検証できる場合にのみ使われることだけです。30% のしきい値と当日の上限は本スキル独自の設定です。

### クローラ分類

| 分類 | User-agent | ブロックの影響 |
|-------|------------|--------------------|
| 学習型 | `GPTBot`, `ClaudeBot`, `Google-Extended`, `Applebot-Extended`, `Meta-ExternalAgent`, `Bytespider`, `CCBot`, `anthropic-ai`, `cohere-ai`, `Amazonbot` | 学習のみオプトアウト、引用への影響なし |
| 検索型 | `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`, `Googlebot`, `Bingbot`, `Applebot`, `DuckAssistBot` | 該当エンジンでの引用資格を喪失 |
| ユーザー起動型 | `Google-Agent`, `ChatGPT-User`, `Perplexity-User`, `Claude-Agent` | 多くが robots.txt を無視するため CDN / WAF で制御（`Claude-User` は遵守） |

`User-agent: *` に対する `Disallow: /` は学習型と検索型の両方をブロックしたものとみなされます。`Google-Extended` は AI Overviews / AI Mode に影響しません。

### 重要度

| レベル | 基準 |
|-------|----------|
| Critical | インデックスまたは引用が不可能: サイト全体の Disallow、誤った noindex、検索ボットのブロック、誤った canonical、CSR のみのメインコンテンツ |
| High | 主要ページの title / description / h1 欠落、JSON-LD パース失敗、hreflang のない多言語サイト、リンク切れ、孤立ページ、Google 選定 canonical の不一致、CWV 不良または viewport 欠落 |
| Medium | sitemap 欠落、OG 欠落、乱れた見出し、空のレジストリメタデータ、未認証の GSC / BWT、`dateModified` のないコンテンツページ |
| Low | 長さ超過、エンティティ名の不統一、`Sitemap:` ディレクティブ欠落 |

廃止・非推奨パラメータに関連する項目は、常に Low の後の「過時パラメータ」セクションに配置されます。

### 禁止事項

| アンチパターン | 理由 |
|--------------|--------|
| キーワードスタッフィング、またはページで扱っていないヒート語を title / description に含める | スパムシグナルであり、Google によって title が書き換えられる |
| クエリ変種のための大量の近似ページ生成 | スケールされたコンテンツ悪用（Scaled content abuse） |
| ページに存在しないコンテンツのマークアップ（偽の FAQ、評価、著者） | 構造化データスパム |
| llms.txt が SEO / AI 可視性を向上させると主張する | 公式見解と矛盾 |
| 順位やトラフィック増加の保証 | 検証不能 |
| Web サーフェスのないプロジェクトへのページ修正 | ハルシネーション |
| 確認なしでの `noindex`、robots.txt ブロック、リモートリポメタデータの変更 | 明確な影響を伴う運用判断 |
| コンテンツ変更なしの日付更新 | フレッシュネス操作 |
| 外部言及の購入または自作自演 | 不自然な言及は効果がなく、未開示の有料掲載はポリシー違反 |
| 「GEO トリック」によるコンテンツの書き換え | プラットフォームを横断する安定した因果証拠なし |
| user-agent に応じて AI ボットに異なるコンテンツを返す | クローキング |
| 裏付けのない「テスト済み」「検証済み」といった主張 | Google は AI 出力に対する人間によるレビューを要求 |

### 適用境界

| 項目 | 動作 |
|------|----------|
| 計画外の変更 | 一切実施しない |
| 日次バッチ外のページ | 内容、日付、`lastmod` は変更せず、修正項目はページレポートに残す |
| 「要ユーザー判断」の項目 | 回答があるまで未変更 |
| `gh repo edit` | `AskUserQuestion` で完全なコマンドを提示して確認し、同意後にのみ実行して `gh repo view` で検証 |
| ビルド成果物 | 直接編集せず、ソースを修正して再ビルド |
| ジェネレータ／呼び出し元管理ファイル | 編集せず、ルール ID と推奨値を添えて「呼び出し元へ引き渡し」として記載 |
| git | `commit` / `push` / `tag` は一切実行しない |
