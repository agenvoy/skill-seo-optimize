# seo-optimize - Documentation

Last updated: 2026-12-30

> Back to [README](../README.md)

## Prerequisites

- An agent harness that loads `SKILL.md` skills and runs shell commands
- Web search, WebFetch, and an interactive choice tool (such as `AskUserQuestion`) in the harness
- Python 3.10 or higher (all three scripts use only the standard library)
- Outbound network access (Step 1 research, Phase B competitor research, live crawling, and Google Trends all make real requests)
- An authenticated `gh` CLI (Phase B-2 searches high-star repos with `gh api`; R9 reads current state with `gh repo view` and runs `gh repo edit` after the user agrees)
- Optional: read-only Search Console and GA4 tools in the harness (enable the GSC inventory, URL Inspection, R17, R18, and conversion analysis)

Without network access, the skill states that this run relies on the `knowledge_anchors.md` snapshot date instead of silently reusing it.

## Installation

`<skills-dir>` is the skill directory your harness scans.

### Clone from GitHub

```bash
git clone https://github.com/agenvoy/skill-seo-optimize.git \
    <skills-dir>/seo-optimize
```

### Verify the Installation

```bash
ls <skills-dir>/seo-optimize/SKILL.md
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py . > /dev/null && echo ok
```

Invoke it from the harness with `/seo-optimize`.

## Configuration

All output lives in the skill-level `{skill_dir}/.doc/`, one folder per domain, and nothing is written into the project.

### Output Layout

```
{skill_dir}/.doc/
├── author.json                     # author names and same_as, shared across domains
├── research/{yyyy-MM-dd}.md        # Phase A report, reused within 24 hours of creation
└── {domain}/
    ├── config.json                 # keywords, competitors, one_liner, decisions, last_analyzed / last_optimized
    ├── research/{yyyy-MM-dd}.md    # Phase B / C digest
    ├── pages/{slug}.md             # one report per page: status, pending fixes, push log
    ├── plan/{yyyy-MM-dd_HH-mm}.md
    ├── applied/{yyyy-MM-dd_HH-mm}.md
    └── analysis/                   # GSC / GA4 / CWV / URL Inspection summaries and legacy URL lists
```

| Item | Rule |
|------|------|
| `{domain}` | Hostname with `.` replaced by `-`: `https://docs.example.com` → `docs-example-com` |
| Domain source | User-supplied URL → `Sitemap:` in `robots.txt`, existing canonical, `wrangler.toml` → GitHub repo `homepageUrl`; asks when a web surface exists but none resolves |
| Packages without a web surface | No prompt; the folder is `github-com-{owner}-{repo}` |
| Subdomains | Only the apex domain unless one is named; each subdomain gets its own folder |

### Author Profile (`author.json`)

The required `sameAs` list for the R10 Person node; asked once and written when missing.

```json
{
  "author_name": "Jane Doe (王小明)",
  "author_name_zh": "王小明 (Jane Doe)",
  "author_url": "https://example.com/",
  "same_as": ["https://example.com/", "https://github.com/janedoe"]
}
```

### Domain Target Settings (`config.json`)

Step 3 designs keywords from competitors and heat, asks, then writes this file; later runs load it and restate the settings in one line, and `--reset` clears it for a fresh design.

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

| Field | Source | Description |
|-------|--------|-------------|
| `primary_keywords` / `secondary_keywords` | Step 3 prompt | A candidate needs the capability in source, 2+ Phase B sources, and B-5 heat data; cold terms are dropped |
| `locales` | Actual language versions | Filled from existing language versions |
| `locale_policy` | Fixed | `per-language-full`: every language is fully optimized with equal weight |
| `engines` | Fixed | Google Search, AI Overviews and AI Mode, ChatGPT, Perplexity, Claude |
| `has_physical_location` | Prompt | `true` triggers `LocalBusiness` schema and GBP advice |
| `domain` | Domain source rule | Omitted for packages without a web surface |
| `keyword_research` | Phase B run date | Phase B reruns at 90+ days |
| `keyword_volume` | Step 3.2 | Anchor, geo, and measurements per primary keyword; Phase B reruns when `recent4w` drops below 50% of the record |
| `competitors` | B-4 | Competitors marked `same` or `opposite` deployment type |
| `decisions` | User or caller instruction | Settled site decisions; Step 3 skips them and plans never conflict with them |
| `one_liner` | Step 4 via R9 | Single source for the README description, GitHub repo description, and topics |
| `ai_usage` | Prompt (R13) | Allow or deny for AI training, AI live input, and search use |
| `last_analyzed` / `last_optimized` | Step 4 / Step 6 | Drive cross-domain review; the 28-day observation window is counted per page from `last_pushed` in `pages/{slug}.md` |

### Fixed Defaults (Never Asked)

| Item | Fixed Value | Effect |
|------|-------------|--------|
| Region / language | Every language version fully optimized | Each language writes its own title, description, JSON-LD, and `og:locale`; `en` heat is measured worldwide, `zh` in Taiwan |
| Target engines | All | OAI-SearchBot is an HTML-only parser, so "main content in initial HTML" always ranks highest and CSR-only sites are Critical |

## Usage

### Basic

```bash
/seo-optimize
```

Runs the full flow on the current directory: research → analyze → competitors → keyword design → heat recheck → targeted research → page reports → daily batch → plan → confirm → apply → verify.

### Plan Only

```bash
/seo-optimize --plan
```

Stops at Step 4 and writes `{skill_dir}/.doc/{domain}/plan/{yyyy-MM-dd_HH-mm}.md` plus the page reports in `pages/`, without touching project files.

### Target a Project and Reset

```bash
/seo-optimize ./my-site --reset
```

Clears the domain's `config.json`, reruns Phase B, and redesigns keywords; existing fields such as `domain` and `ai_usage` are kept without asking again.

### Call from Another Flow

```bash
/seo-optimize /path/to/project
```

Step 2 detection, not the caller, sets the scope: an `origin` on `github.com` always checks R9; non-empty `web_surfaces` checks the page layer and crawler directives; `code_type` of `library` / `cli` checks R8 and R10. Files the caller says it generates are checked but never edited, and fixes are marked "handed to caller". The caller likewise applies only the daily batch and site-wide items in the plan.

### Run the Analyzer Manually

```bash
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py ./my-site \
    | jq '{code_type, web_surfaces, crawler_directives}'
```

A missing path prints `{"error": "Path does not exist: ..."}`; no argument prints usage and exits with code `1`.

### Crawl the Live Site

```bash
git log --diff-filter=D --name-only --format= -- 'public/*.html' \
    | sed 's#^public/##' > legacy.txt
python3 -I <skills-dir>/seo-optimize/scripts/crawl_site.py https://example.com \
    --legacy legacy.txt --limit 500 \
    | jq '{status_counts, probes, legacy, broken: .links.broken_links}'
```

An origin without `http://` / `https://` prints `[Invalid] origin: ...` and exits with code `1`; an unreadable legacy list prints `[Not found] legacy: ...`.

### Measure Keyword Heat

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

Each batch holds up to 4 terms plus the anchor, and batches are rescaled through the anchor onto one scale; a rate-limited batch is recorded in `errors` without stopping the rest.

## CLI Reference

### Slash Command Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `PROJECT_PATH` | Current directory | Project root |
| `--plan` | — | Produce the plan only, modify no files |
| `--reset` | — | Clear `{skill_dir}/.doc/{domain}/config.json` and redesign keywords |

### Scripts

| Script | Syntax | Description |
|--------|--------|-------------|
| `analyze_seo.py` | `analyze_seo.py <project_path>` | Local source inventory as JSON |
| `crawl_site.py` | `crawl_site.py <origin> [--legacy FILE] [--limit N]` | Crawl one host; `--limit` defaults to `2000` |
| `trends.py` | `trends.py --anchor TERM [--geo G1,G2] [--time T] [--hl HL] TERM...` | Google Trends relative heat; `--geo` defaults to `US` (`WW` for worldwide), `--time` to `today 12-m`, `--hl` to `en-US` |

### Workflow

| Step | Name | Output / Behavior |
|------|------|-------------------|
| 1 | Research | Reuses a report created in the last 24 hours; otherwise Phase A: A-1 twelve queries, A-2 five live-fetched primary sources, A-5 standards tracking; rewrites `knowledge_anchors.md` when needed |
| 2 | Analyze | Reads the last plan / applied; `analyze_seo.py` inventory; with a deployed domain, `crawl_site.py`, PageSpeed Insights, and GSC / URL Inspection / GA4; studies the target and checks it against the Step 1 report |
| 2.5 | Competitors | Phase B: B-1 first page, B-2 GitHub high-star repos, B-3 Hacker News, B-4 competitor terms, B-5 heat |
| 3 | Design | Designs candidates from heat × competitor overlap × source capability; asks keywords, locality, AI usage |
| 3.2 | Recheck | Re-measures phrases headed for title / description / H1 and lets the user filter them |
| 3.5 | Targeted research | Phase C: extra queries by locality and target engine |
| 4 | Plan | Matches `CHANGELOG.md` breaking changes and R1–R23, creates or updates one report per page, picks the daily batch, writes the plan, presents it, and waits for confirmation |
| 5 | Apply | Applies only listed, non-rejected items, limited to daily-batch pages and site-wide items |
| 6 | Verify | Writes the applied report and self-check list; marks pushed pages as observing; the response ends with "newly found rules" |

### Research Source Tiers

| Tier | Source | Trust |
|------|--------|-------|
| 1 | `developers.google.com/search`, Search Central Blog, `web.dev`, OpenAI / Anthropic / Perplexity crawler docs, `schema.org` | Highest; overrides all other tiers |
| 2 | SE Ranking / Ahrefs / Semrush / Whitespark data studies, GEO papers | High; sample size and date required |
| 3 | Search Engine Land, Search Engine Journal, named consultants | Medium; supplementary only |
| 4 | AEO / GEO SaaS vendor guides | Distrusted by default (conflict of interest) |

### Standards Tracking (A-5)

| Source | Tracked |
|--------|---------|
| IANA well-known URIs registry | New AI / agent / MCP suffixes and status changes |
| IETF aipref, webbotauth | Draft versions, WGLC, RFC progress |
| llmstxt.org, Cloudflare Content Signals | Spec version and syntax |
| MCP Server Card, auth.md, Cloudflare Agent Readiness | Well-known paths, required endpoints, checks |
| Google / OpenAI / Anthropic crawler pages, Bing Webmaster Blog | Declared support for `Content-Usage`, Content-Signal, TDMRep, llms.txt |

### Analyzer Output JSON (`analyze_seo.py`)

| Field | Description |
|-------|-------------|
| `code_type` | `library` / `cli` / `web-app` / `docs-site` / `static-site` / `unknown` |
| `web_surfaces` | Deployable sites grouped by `public` / `dist` / `docs` and similar (`root`, `page_count`, `has_index`, `kind`) |
| `web_framework` | Detected from config files: `next`, `astro`, `nuxt`, `sveltekit`, `docusaurus`, `mkdocs`, `hugo`, `jekyll`, `vitepress`, `gatsby`, `remix`, `vite` |
| `deploy_targets` | Deploy configs present at the root (`wrangler.toml`, `vercel.json`, `netlify.toml`, `Dockerfile`, and more) |
| `git_remote` | First remote URL in `.git/config` |
| `package_metadata` | npm / Go module / PyPI / Packagist name, description, keywords |
| `crawler_directives` | robots.txt, user-agents, blocked training and retrieval bots, `Sitemap:` directives, sitemap files and generators, llms.txt, manifest |
| `metadata_apis` | Where metadata is authored (Next `metadata`, `useSeoMeta`, `useHead`, `<svelte:head>`, Helmet, inline JSON-LD, hreflang) and IndexNow calls |
| `pages` | Per HTML page: title and display width, description and display width, canonical, lang, robots, OG, Twitter, JSON-LD types / parse failures / `dateModified` / `jsonld_missing` / `jsonld_no_rich_result`, `viewport`, `data_nosnippet`, `site_verification`, `csr_shell`, hreflang, h1, h2 count, word count (max 200) |
| `contents` | Per Markdown file: frontmatter title / description / keywords, h1, word count (max 200) |

Title and description length is display width: CJK and full-width characters count 2, others count 1. `jsonld_missing` follows the Google rich result required properties in `references/jsons/schema_required.json`; `csr_shell` is `true` when the page has only an empty SPA mount point and fewer than 50 words.

### Crawler Output JSON (`crawl_site.py`)

| Field | Description |
|-------|-------------|
| `robots_txt`, `sitemaps`, `sitemap_url_count` | robots.txt status and body, sitemap sources and URL count |
| `foreign_hosts_in_sitemaps` | Sitemaps for other hosts in the index, counted but not crawled |
| `status_counts` | Page count per HTTP status |
| `composition` | Share of sitemap URLs per path prefix (top 10) |
| `probes` | Redirect chains for `missing_page`, `http_root`, `index_html`, `slash_variant`, `html_variant` |
| `legacy` | Redirect chain for each legacy URL |
| `links` | Internal link graph: broken links, orphans, depth ≥ 4, links to redirects, generic anchors (`references/jsons/generic_anchors.json`), inlink distribution |
| `agent_discovery` | Home Link header, `/.well-known/api-catalog`, `/auth.md`, OAuth metadata, `/openapi.json` |
| `pages` | Per-page `<head>` inventory including `viewport`, `jsonld_missing`, `depth`, `inlinks` |

### Rule Routing

| Situation | Active Rules |
|-----------|--------------|
| Non-empty `web_surfaces` | R1–R7, R10–R23 |
| `code_type` is `library` or `cli` | R8, R10 |
| `git remote` on `github.com` | R9, regardless of `code_type` or web surface |
| Both hold | All, with consistent descriptions and keywords on both sides |
| `library` / `cli` without a web surface | Reports no web SEO surface; R8 and R10 only (plus R9 on GitHub) |

### Rules

| Rule | Scope | Trigger |
|------|-------|---------|
| R1 | Title | Empty, display width > 60, duplicate, missing primary keyword, mismatched with page content; GSC intent gaps; definition pages may become questions |
| R2 | Meta description | Missing, display width > 160, site-wide duplicate, equal to title, describes content the page lacks |
| R3 | Canonical / robots meta / lang / hreflang | Missing or wrong canonical, missing `lang`, accidental `noindex`, missing or non-reciprocal hreflang |
| R4 | Open Graph / Twitter Card | Any of `og:title` / `og:description` / `og:image` / `og:url` missing |
| R5 | Heading hierarchy | h1 count ≠ 1, h1 unrelated to title, long page without h2, main content indistinguishable from navigation |
| R6 | JSON-LD | Content matches a schema but is unmarked, parse failures, missing required properties, missing `dateModified` |
| R7 | robots.txt / sitemap / llms.txt | Blocked retrieval bots, missing or mismatched sitemap, web surface without llms.txt |
| R8 | Package registry page | Empty description or missing keyword, empty keywords |
| R9 | GitHub repo and README | Description, topics, homepage out of sync with `one_liner` |
| R10 | Entity consistency | Inconsistent project / author names, Person `sameAs` missing `author.json` entries |
| R11 | Initial HTML | `csr_shell` is `true` |
| R12 | Index submission and measurement | GSC / Bing Webmaster Tools unverified, deploy pipeline without IndexNow |
| R13 | AI usage preferences | An implementable A12 mechanism undeclared or with outdated syntax |
| R14 | Favicon | Missing, not 1:1, smaller than 48x48, or SVG only |
| R15 | URL migration and redirects | Missing paths returning 3xx, multi-hop or 302 / 307, legacy URLs redirected to home |
| R16 | Index scope | A non-primary prefix at 30%+ of the sitemap, thin templates, indexable user-generated pages |
| R17 | Query ownership | 2+ URLs each taking 20%+ of one query's impressions |
| R18 | Index status | URL Inspection not indexed, Google-selected canonical differs, blocked, crawled before `lastmod` |
| R19 | Core Web Vitals and mobile | CrUX LCP / INP / CLS p75 above thresholds, missing viewport |
| R20 | Internal links | Broken links, orphans, deep pages, links to redirects, generic anchors |
| R21 | Agent discovery | Link header, API Catalog, auth.md pointing to missing resources or mismatching the real API / OAuth |
| R22 | Agent accessibility | Buttons, links, or images without a name |
| R23 | Update scope and pace | Version strings shared site-wide, per-version page copies, 30%+ of URLs with `lastmod` in the last 7 days, HTML without `ETag`; the daily batch applies on every run |

### Daily Batch

| Item | Rule |
|------|------|
| 7-day cap | `max(1, ceil(N × 0.3) − 1)`, where N is the number of sitemap URLs on the host |
| Daily quota | `min(ceil(cap ÷ 7), cap − URLs changed or pushed in the last 7 days)`, never below 0 |
| Order | Pages already changing today → higher severity → higher GSC impressions |
| Skipped | Pages pushed less than 28 days ago, awaiting a user decision, or removed |
| Exempt | Critical items, wrong content, security, breaking changes |
| Dates | Only batch pages whose visible text changed get a new date, `lastmod`, and IndexNow submission |

**Traffic cooldown risk:** changing `lastmod` and page dates across many pages in a short time may cool down site traffic. This is a user observation, not a documented Google rule; Google only states that rankings may fluctuate while significant changes are recrawled and that `lastmod` is used only when verifiably accurate. The 30% threshold and the quota are defined by this skill.

### Crawler Classes

| Class | User-agent | Effect of Blocking |
|-------|------------|--------------------|
| Training | `GPTBot`, `ClaudeBot`, `Google-Extended`, `Applebot-Extended`, `Meta-ExternalAgent`, `Bytespider`, `CCBot`, `anthropic-ai`, `cohere-ai`, `Amazonbot` | Opts out of training only; citations unaffected |
| Retrieval | `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`, `Googlebot`, `Bingbot`, `Applebot`, `DuckAssistBot` | Forfeits citation in that engine |
| User-triggered | `Google-Agent`, `ChatGPT-User`, `Perplexity-User`, `Claude-Agent` | Mostly ignore robots.txt; handle at the CDN / WAF (`Claude-User` complies) |

`User-agent: *` with `Disallow: /` counts as blocking both training and retrieval bots. `Google-Extended` does not affect AI Overviews / AI Mode.

### Severity

| Level | Criteria |
|-------|----------|
| Critical | Page cannot be indexed or cited: site-wide Disallow, accidental noindex, blocked retrieval bots, wrong canonical, main content only in CSR |
| High | Key page missing title / description / h1, JSON-LD parse failure, multilingual site without hreflang, broken links, orphans, Google-selected canonical mismatch, poor CWV or missing viewport |
| Medium | Missing sitemap, missing OG, messy headings, empty registry metadata, unverified GSC / BWT, content page without `dateModified` |
| Low | Over-length, inconsistent entity names, missing `Sitemap:` directive |

Items tied to obsolete parameters always go in an "obsolete parameters" section after Low.

### Forbidden Actions

| Anti-pattern | Reason |
|--------------|--------|
| Keyword stuffing, or heat terms the page never covers in title / description | Spam signal; Google also rewrites such titles |
| Mass near-duplicate pages for query variants | Scaled content abuse |
| Marking up content absent from the page (fake FAQ, ratings, authors) | Structured data spam |
| Claiming llms.txt improves SEO / AI visibility | Contradicts official position |
| Promising ranking or traffic gains | Unverifiable |
| Page fixes for projects without a web surface | Hallucination |
| Changing `noindex`, robots.txt blocks, or remote repo metadata without confirmation | Operational decisions with visible consequences |
| Updating dates without content changes | Freshness manipulation |
| Buying or self-seeding off-site mentions | Inauthentic mentions do not help; undisclosed paid placement violates policy |
| Rewriting content with "GEO tricks" | No stable cross-platform causal evidence |
| Serving AI bots different content by user-agent | Cloaking |
| Unbacked "tested" or "verified" claims | Google requires human review of AI output |

### Apply Boundaries

| Item | Behavior |
|------|----------|
| Changes outside the plan | Never |
| Pages outside the daily batch | Content, dates, and `lastmod` stay unchanged; fixes stay in the page report |
| Items marked "needs user decision" | Untouched until answered |
| `gh repo edit` | Asked through `AskUserQuestion` with the full command; runs only on consent and is verified with `gh repo view` |
| Build artifacts | Not edited directly; fix the source and rebuild |
| Generator- or caller-managed files | Not edited; listed as "handed to caller" with rule ID and suggested value |
| git | Never runs `commit` / `push` / `tag` |
