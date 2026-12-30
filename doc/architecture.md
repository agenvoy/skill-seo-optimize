# seo-optimize - Architecture

Last updated: 2026-12-30

> Back to [README](../README.md)

## Overview

```mermaid
graph TB
    User[User or caller<br/>/seo-optimize] --> Skill[SKILL.md<br/>Orchestration]
    Skill --> Research[research_protocol.md<br/>Phase A / B / C]
    Research --> Web[Web search + WebFetch<br/>Tier 1 primary sources]
    Research <--> Anchors[knowledge_anchors.md<br/>Position snapshot A1–A13]
    Research --> Trends[trends.py<br/>Google Trends heat]
    Skill --> Analyze[analyze_seo.py<br/>Source inventory]
    Skill --> Crawl[crawl_site.py<br/>Live crawl]
    Skill --> Data[GSC / GA4 / PageSpeed<br/>Field data]
    Skill --> Ask[AskUserQuestion<br/>Keywords / locality / AI usage]
    Ask --> Store[(.doc/domain/<br/>config / research / analysis)]
    Data --> Store
    Analyze --> Rules[optimization_rules.md<br/>Routing + R1–R23]
    Crawl --> Rules
    Store --> Rules
    Research --> Rules
    Rules --> Reports[pages/slug.md<br/>one report per page]
    Reports --> Batch[Daily batch<br/>R23 quota and order]
    Batch --> Plan[plan/ts.md]
    Plan --> Gate{User confirms}
    Gate -->|Confirmed| Apply[Apply file changes]
    Apply --> Applied[applied/ts.md]
    Applied -->|pages/slug.md status and last_pushed| Reports
```

## Module: Research Protocol

Phase A captures the last six months of SEO / AEO / GEO state and tracks standards; Phase B supplies competitor and heat evidence for keyword design; Phase C adds queries by locality and target engine.

```mermaid
graph TB
    subgraph PhaseA[Phase A: Step 1]
        Cache{research/ has a report created within 24 hours} -->|Yes| Reuse[Reuse report]
        Cache -->|No| A1[A-1 twelve parallel queries]
        Cache -->|No| A2[A-2 five live-fetched primary sources]
        Cache -->|No| A5[A-5 standards tracking<br/>IANA / IETF / llmstxt / MCP / auth.md]
        A1 --> Tier[A-3 source tiers 1–4]
        A2 --> Tier
        A5 --> Tier
        Tier --> Conflict[A-4 conflict handling]
        Conflict -->|Agrees with Tier 1| Actionable[Actionable conclusions]
        Conflict -->|Overturned by Tier 1| Myth[Industry myths column]
    end
    subgraph PhaseB[Phase B: Step 2.5]
        Seed[Seed terms<br/>2–4 per language] --> B1[B-1 first results page]
        Seed --> B2[B-2 gh api high-star repos]
        Seed --> B3[B-3 Hacker News]
        B1 --> B4[B-4 3+ competitors<br/>10+ terms per language]
        B2 --> B4
        B4 --> B5[B-5 heat measurement]
    end
    subgraph PhaseC[Phase C: Step 3.5]
        Local[Locality / target engines] --> C1[Extra queries]
    end
    Anchors[knowledge_anchors.md] -->|Detect changes| Conflict
    Conflict -->|Rewrite in place on mismatch| Anchors
    B5 --> Trends[trends.py]
    Actionable --> Report[research/date.md]
    Myth --> Report
    Report --> Digest[domain/research/date.md]
    B5 --> Digest
    C1 --> Digest
```

## Module: Analyzer (analyze_seo.py)

Mechanical inventory only: code type and deployable web surfaces are reported separately, and a missing surface is reported as missing.

```mermaid
graph TB
    subgraph Analyzer[analyze_seo.py]
        Iter[_iter_files<br/>skips node_modules / dist etc.] --> HTML[parse_html]
        Iter --> MD[parse_content]
        Iter --> Crawler[collect_crawler_directives]
        Iter --> APIs[scan_metadata_apis]
        HTML --> Meta[_collect_meta<br/>description / robots / OG / viewport / verification]
        HTML --> Links[_collect_links<br/>canonical / hreflang]
        HTML --> LD[_collect_jsonld<br/>types / dateModified / parse failures]
        LD --> Req[_check_required<br/>missing required properties]
        HTML --> CSR[csr_shell / data_nosnippet]
        Crawler --> Robots[_classify_robots_agents<br/>training / retrieval]
        HTML --> Group[group_web_surfaces]
        FW[detect_web_framework] --> Type[detect_code_type]
        Pkg[collect_package_metadata<br/>npm / Go / PyPI / Packagist]
    end
    Root[PROJECT_PATH] --> Iter
    Root --> FW
    Root --> Pkg
    Schema[references/jsons/<br/>schema_required.json] --> Req
    Group --> Out[JSON output]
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

## Module: Live Crawl (crawl_site.py)

Crawls a single host to capture live state that source code cannot show: redirects, 404 handling, legacy URLs, and the internal link graph.

```mermaid
graph TB
    subgraph CrawlSite[crawl_site.py]
        Origin[origin] --> Robots[robots.txt]
        Robots --> Sitemaps[sitemap_urls<br/>other hosts counted only]
        Sitemaps --> Pages[page<br/>16 parallel workers]
        Sitemaps --> Comp[composition<br/>path prefix share]
        Origin --> Probes[probes<br/>missing / http / index.html<br/>slash / .html variants]
        Legacy[--legacy URL list] --> Hop[hop<br/>redirect chain]
        Pages --> Graph[link_graph<br/>broken / orphan / depth / redirect / generic anchor]
        Origin --> Agent[agent_discovery<br/>Link header / api-catalog / auth.md / OAuth]
    end
    Git[git history<br/>deleted or renamed pages] --> Legacy
    Anchors[references/jsons/<br/>generic_anchors.json] --> Graph
    Probes --> R15[R15]
    Hop --> R15
    Comp --> R16[R16]
    Graph --> R20[R20]
    Agent --> R21[R21]
    Pages --> R6R19[R6 / R19]
```

## Module: Heat Measurement (trends.py)

Chains multiple Google Trends comparisons through one anchor so terms from different batches stay comparable.

```mermaid
graph LR
    subgraph TrendsPy[trends.py]
        Terms[Term list] --> Batch[Anchor + 4 terms per batch]
        Batch --> Explore[explore API<br/>TIMESERIES widget]
        Explore --> Multi[multiline API<br/>time series]
        Multi --> Win[avg / recent12w / recent4w]
        Win --> Scale[Rescale to first batch anchor]
        Scale --> Rows[Sort by avg]
    end
    Geo[--geo WW / TW] --> Batch
    Rows --> Out[JSON: geo → rows / errors]
    Out --> B5[Phase B-5 / Step 3.2]
```

## Module: Rule Routing

`code_type`, `web_surfaces`, and the git remote select the active rule groups, and the forbidden-actions table filters every suggestion.

```mermaid
graph TB
    subgraph Routing[optimization_rules.md]
        In[Analysis results] --> HasWeb{web_surfaces non-empty}
        In --> IsPkg{code_type is library / cli}
        In --> IsGH{remote on github.com}
        HasWeb -->|Yes| Page[R1–R7 page layer and crawler directives<br/>R11–R16 HTML / indexing / AI prefs / favicon / redirects / scope<br/>R19–R23 CWV / links / agent discovery / accessibility / update pace]
        HasWeb -->|Yes and GSC readable| GSC[R17 query ownership<br/>R18 index status]
        IsPkg -->|Yes| Pkg[R8 registry page]
        IsGH -->|Yes| GH[R9 repo description / topics / homepage]
        Page --> Entity[R10 entity consistency]
        Pkg --> Entity
        HasWeb -->|No and IsPkg| NoWeb[Report no web SEO surface]
        Entity --> Filter[Forbidden-action filter]
        GSC --> Filter
        GH --> Filter
        Filter --> Severity[Severity<br/>Critical / High / Medium / Low / Obsolete]
    end
    Severity --> Plan[plan/ts.md]
```

## Module: Daily Batch

Every page keeps its own report, and each run pushes only the best-suited pages, so a site updated daily never changes a large share of its pages at once.

```mermaid
graph TB
    subgraph Daily[R23 daily batch]
        Reports[pages/slug.md<br/>pending] --> Eligible{Observing or awaiting decision}
        Eligible -->|Yes| Wait[Stay queued]
        Eligible -->|No| Rank[Changing today → severity → GSC impressions]
        Used[URLs changed or pushed in 7 days] --> Quota[Daily quota<br/>7-day total stays under 30%]
        Rank --> Pick[Daily batch]
        Quota --> Pick
        Urgent[Critical / wrong content / security / breaking change] -->|Bypasses quota| Pick
    end
    Pick --> Plan[plan/ts.md]
    Plan -->|Confirmed and applied| Observe[Observing for 28 days]
    Observe --> Reports
```

## Module: Domain Store

Information that belongs to one domain lives in `{skill_dir}/.doc/{domain}/`; the shared rule files never carry project-specific decisions.

```mermaid
graph TB
    subgraph Doc[skill_dir/.doc]
        Author[author.json<br/>author names / same_as]
        Shared[research/date.md<br/>Phase A report]
        subgraph Domain[Domain folder]
            Config[config.json<br/>keywords / competitors / one_liner / decisions]
            Digest[research/date.md<br/>Phase B / C]
            PageReports[pages/slug.md<br/>page reports / status / last_pushed]
            Plans[plan/ts.md]
            Applied[applied/ts.md]
            Analysis[analysis/<br/>gsc / ga4 / cwv / inspect / legacy]
        end
    end
    Plans -->|Last conclusions| Step2[Step 2 recheck]
    Applied -->|Unapplied / manual follow-up| Step2
    PageReports -->|Pending pages| Plans
    PageReports -->|last_pushed| Window{28+ days ago}
    Window -->|Yes| Compare[Compare equal windows before and after]
    Window -->|No| Hold[Observation window too short, no verdict]
    Author --> R10[R10 Person sameAs]
    Config --> R9[R9 one_liner]
```

## Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant S as SKILL.md
    participant R as Research protocol
    participant A as analyze_seo.py
    participant W as crawl_site.py
    participant T as trends.py
    participant D as .doc/domain
    participant P as Project files
    U->>S: /seo-optimize [PATH] [--plan] [--reset]
    S->>R: Phase A (or reuse a report created within 24 hours)
    R-->>S: research/date.md (updates knowledge_anchors.md if needed)
    S->>D: Read last plan / applied / config
    S->>A: Inventory PROJECT_PATH
    A-->>S: code_type / web_surfaces / pages ...
    opt Deployed domain
        S->>W: Crawl origin + legacy URL list
        W-->>S: probes / legacy / links / agent_discovery
        S->>S: GSC / URL Inspection / GA4 / PageSpeed
    end
    opt Keywords need redesign
        S->>R: Phase B (B-1 to B-4)
        R->>T: B-5 per-term heat
        T-->>R: avg / recent12w / recent4w
        S->>U: Keywords, locality, AI usage
        U-->>S: Answers
        S->>T: Step 3.2 phrase re-measurement
        S->>U: Heat table for filtering
        S->>D: Write config.json
    end
    S->>R: Phase C targeted research
    S->>D: pages/slug.md for every page
    S->>S: Pick the daily batch by R23
    S->>D: plan/ts.md (updates last_analyzed)
    S->>U: Present plan summary
    alt --plan
        S-->>U: Stop
    else User confirms
        S->>P: Apply item by item (no git writes)
        S->>U: Ask before gh repo edit
        S->>D: applied/ts.md (updates last_optimized only when something applied)
        S->>D: pages/slug.md (pushed pages: observing + last_pushed)
        S-->>U: Results + newly found rules
    end
```

## State Machine

```mermaid
stateDiagram-v2
    [*] --> Research
    Research --> Analyze: Report saved or reused
    Research --> Analyze: Offline (snapshot date stated)
    Analyze --> Competitors: No keyword_research / 90+ days / heat drop / --reset
    Analyze --> LoadConfig: Keywords still valid
    Competitors --> Design
    Design --> Recheck
    Recheck --> Design: User changes terms
    Recheck --> TargetedResearch: Filter passed
    LoadConfig --> TargetedResearch
    TargetedResearch --> PageReports
    PageReports --> DailyBatch: rank pending pages within quota
    DailyBatch --> Plan
    Plan --> [*]: --plan
    Plan --> AwaitConfirm
    AwaitConfirm --> Apply: User confirms
    AwaitConfirm --> [*]: User rejects
    Apply --> Verify
    Verify --> [*]
```
