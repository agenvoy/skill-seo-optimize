最終更新: 2026-12-30

> [!NOTE]
> この README は [SKILL](https://github.com/agenvoy/skill-readme-generate) によって生成されました。<br>
> この skill の実装はすべて agent によって生成され、開発者は input / output の調整のみを行いました。

***

<p align="center">
<strong>SEO AND AEO GROUNDED IN THIS SEASON'S RESEARCH!</strong>
</p>

<p align="center">
<a href="../LICENSE"><img src="https://img.shields.io/github/license/agenvoy/skill-seo-optimize?include_prereleases&style=for-the-badge" alt="License"></a>
</p>

<p align="center">
<a href="../README.md">English</a> · <a href="./README.zh.md">繁體中文</a> · <strong>日本語</strong> · <a href="./README.ko.md">한국어</a>
</p>

***

> 必須の一次情報リサーチ、競合キーワードヒート測定、ライブサイト監査を備えた Python ベースの Claude Code 向け AI SEO スキル

## 目次

- [機能](#機能)
- [アーキテクチャ](#アーキテクチャ)
- [ライセンス](#ライセンス)

## 機能

> `/seo-optimize [PROJECT_PATH] [--plan] [--reset]` · [ドキュメント](./doc.ja.md)

- **必須の一次情報リサーチ** — 24時間以内に作成されたレポートがない場合、12個のクエリを並列実行し Google、OpenAI、Anthropic の公式ドキュメントと IETF／IANA 標準ステータスをライブ取得して、公式に否定された主張を迷信欄へ移し、最後に新しく判明した規範テーブルを出力します。
- **競合ベースのキーワードヒート** — 人気度で3つ以上の競合を選定し各言語10語以上を収集して、Google Trends のヒートを単一アンカーでバッチ間正規化し、検索需要のない語を除外した上でタイトル向けフレーズを再測定してユーザーの絞り込みに掛けます。
- **サーフェス認識の R1–R23 ルーティング** — アナライザーがコード種別とデプロイ可能な Web サーフェスを個別に棚卸しするため、サイトを持たないライブラリや CLI には架空のページ修正ではなくレジストリ、GitHub リポ、エンティティ整合性のみを適用します。
- **ライブクロールとフィールドデータ** — デプロイ済みサイトの sitemap、リダイレクト、404 プローブ、git 履歴由来の旧 URL、内部リンクグラフをクロールし、Search Console・GA4・CrUX から保護対象ページを特定し、該当ページの前回反映から28日未満または core update 中は効果判定を保留します。
- **ページ別レポートと日次バッチ** — 毎日更新されるサイトでの毎日の実行を想定し、ページごとのレポートをドメイン別に保存して、1回の実行では当日の上限内で最適なページだけを反映します。ルール ID 付きの計画は変更前に確認を待ち、git への書き込みは一切行いません。

## アーキテクチャ

> [詳細アーキテクチャ](./architecture.ja.md)

```mermaid
graph TB
    User[ユーザー] -->|/seo-optimize| Skill[SKILL.md<br/>オーケストレーション]
    Skill --> Research[リサーチプロトコル<br/>Phase A / B / C]
    Research --> Anchors[knowledge_anchors.md<br/>立場スナップショット]
    Skill --> Analyze[analyze_seo.py<br/>ソース棚卸し]
    Skill --> Crawl[crawl_site.py<br/>ライブクロール]
    Research --> Trends[trends.py<br/>キーワードヒート]
    Analyze --> Rules[optimization_rules.md<br/>R1–R23 ルーティング]
    Crawl --> Rules
    Trends --> Rules
    Rules --> Reports[ページレポート<br/>1ページ1件]
    Reports --> Plan[計画 + 日次バッチ<br/>確認待ち]
    Plan --> Apply[適用 + 結果レポート]
```

## ライセンス

このプロジェクトは [MIT LICENSE](../LICENSE) の下で公開されています。
