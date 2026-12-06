最後更新：2026-12-07

> [!NOTE]
> 此 README 由 [SKILL](https://github.com/agenvoy/skill-readme-generate) 生成。<br>
> 此 skill 的實作內容全由 agent 生成，開發者僅針對 input / output 進行調整。

***

<p align="center">
<strong>SEO AND AEO GROUNDED IN THIS SEASON'S RESEARCH!</strong>
</p>

<p align="center">
<a href="../LICENSE"><img src="https://img.shields.io/github/license/agenvoy/skill-seo-optimize?include_prereleases&style=for-the-badge" alt="License"></a>
</p>

<p align="center">
<a href="../README.md">English</a> · <strong>繁體中文</strong> · <a href="./README.ja.md">日本語</a> · <a href="./README.ko.md">한국어</a>
</p>

***

> Claude Code 的 AI SEO skill，具備強制一手來源研究、競品關鍵字熱度與線上站稽核

## 目錄

- [功能特點](#功能特點)
- [架構](#架構)
- [授權](#授權)
- [Author](#author)

## 功能特點

> `/seo-optimize [PROJECT_PATH] [--plan] [--reset]` · [完整文件](./doc.zh.md)

- **一手來源強制研究** — 3 日內沒有研究報告就並行十二組查詢、實抓 Google／OpenAI／Anthropic 一手文件與 IETF、IANA 標準狀態，被官方推翻的業界說法歸入迷思欄，回應最後列出本次發現的新規範。
- **競品熱度驅動關鍵字** — 依熱度選出至少 3 個競品、中英各收 ≥ 10 個用詞，以 Google Trends 同一 anchor 跨批次換算熱度，冷僻詞直接淘汰，寫進 title 的詞組再量一次交由使用者篩選。
- **依 surface 分流 R1–R21** — 分析器把程式碼類型與可部署 web surface 分開盤點，無網站的函式庫／CLI 只處理套件登錄頁、GitHub repo 與實體一致性，不虛構頁面優化。
- **線上爬取與實測數據** — 爬取部署站的 sitemap、導向、404 探測、git 歷史推出的舊網址與站內連結圖，搭配 Search Console、GA4 與 CrUX 標出保護頁，距上次優化未滿 28 天或遇 core update 不判成效。
- **網域資料夾與確認閘門** — 研究、config、規劃與執行結果依網域集中在 skill 層，修改前先出帶規則編號的規劃等待確認，`gh repo edit` 需同意才執行，不做任何 git 寫入。

## 架構

> [完整架構](./architecture.zh.md)

```mermaid
graph TB
    User[使用者] -->|/seo-optimize| Skill[SKILL.md<br/>流程協調]
    Skill --> Research[研究協定<br/>Phase A / B / C]
    Research --> Anchors[knowledge_anchors.md<br/>立場快照]
    Skill --> Analyze[analyze_seo.py<br/>原始碼盤點]
    Skill --> Crawl[crawl_site.py<br/>線上爬取]
    Research --> Trends[trends.py<br/>關鍵字熱度]
    Analyze --> Rules[optimization_rules.md<br/>R1–R21 路由]
    Crawl --> Rules
    Trends --> Rules
    Rules --> Plan[規劃檔<br/>等待確認]
    Plan --> Apply[套用 + 執行結果]
```

## 授權

本專案採用 [MIT LICENSE](../LICENSE)。

## Author

Just [open an issue](https://github.com/agenvoy/skill-seo-optimize/issues/new) to share an idea.

<a href="https://github.com/agenvoy/skill-seo-optimize/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=agenvoy/skill-seo-optimize&cache_bust=2026-12-07" alt="skill-seo-optimize contributors" />
</a>

***

©️ 2026 [Pardn Chiu (邱敬幃)](https://www.linkedin.com/in/pardnchiu)
