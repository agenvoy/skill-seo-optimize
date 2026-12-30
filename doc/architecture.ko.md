# seo-optimize - 아키텍처

최종 업데이트: 2026-12-30

> [README](./README.ko.md)로 돌아가기

## 개요

```mermaid
graph TB
    User[사용자 또는 호출자<br/>/seo-optimize] --> Skill[SKILL.md<br/>오케스트레이션]
    Skill --> Research[research_protocol.md<br/>Phase A / B / C]
    Research --> Web[웹 검색 + WebFetch<br/>Tier 1 1차 출처]
    Research <--> Anchors[knowledge_anchors.md<br/>입장 스냅샷 A1–A13]
    Research --> Trends[trends.py<br/>Google Trends 히트]
    Skill --> Analyze[analyze_seo.py<br/>소스 목록화]
    Skill --> Crawl[crawl_site.py<br/>라이브 크롤링]
    Skill --> Data[GSC / GA4 / PageSpeed<br/>필드 데이터]
    Skill --> Ask[AskUserQuestion<br/>키워드 / 지역성 / AI 사용]
    Ask --> Store[(.doc/domain/<br/>config / research / analysis)]
    Data --> Store
    Analyze --> Rules[optimization_rules.md<br/>라우팅 + R1–R23]
    Crawl --> Rules
    Store --> Rules
    Research --> Rules
    Rules --> Reports[pages/slug.md<br/>페이지당 리포트 1개]
    Reports --> Batch[일일 배치<br/>R23 한도와 순서]
    Batch --> Plan[plan/ts.md]
    Plan --> Gate{사용자 확인}
    Gate -->|확인됨| Apply[파일 변경 적용]
    Apply --> Applied[applied/ts.md]
    Applied -->|pages/slug.md 상태와 last_pushed| Reports
```

## Module: 리서치 프로토콜

Phase A는 최근 6개월간의 SEO / AEO / GEO 현황을 수집하고 표준을 추적하며, Phase B는 키워드 설계를 위한 경쟁사 및 히트 근거를 제공하고, Phase C는 지역성과 대상 엔진에 따라 쿼리를 추가합니다.

```mermaid
graph TB
    subgraph PhaseA[Phase A: Step 1]
        Cache{research/에 24시간 이내 생성된 리포트 존재} -->|예| Reuse[리포트 재사용]
        Cache -->|아니오| A1[A-1 12개 병렬 쿼리]
        Cache -->|아니오| A2[A-2 5개 1차 출처 라이브 수집]
        Cache -->|아니오| A5[A-5 표준 추적<br/>IANA / IETF / llmstxt / MCP / auth.md]
        A1 --> Tier[A-3 출처 등급 1–4]
        A2 --> Tier
        A5 --> Tier
        Tier --> Conflict[A-4 충돌 처리]
        Conflict -->|Tier 1과 일치| Actionable[실행 가능한 결론]
        Conflict -->|Tier 1에 의해 부정됨| Myth[업계 미신 열]
    end
    subgraph PhaseB[Phase B: Step 2.5]
        Seed[시드 용어<br/>언어별 2–4개] --> B1[B-1 첫 번째 검색 결과 페이지]
        Seed --> B2[B-2 gh api 고스타 저장소]
        Seed --> B3[B-3 Hacker News]
        B1 --> B4[B-4 경쟁사 3개 이상<br/>언어별 10개 이상 용어]
        B2 --> B4
        B4 --> B5[B-5 히트 측정]
    end
    subgraph PhaseC[Phase C: Step 3.5]
        Local[지역성 / 대상 엔진] --> C1[추가 쿼리]
    end
    Anchors[knowledge_anchors.md] -->|변경 감지| Conflict
    Conflict -->|불일치 시 제자리 수정| Anchors
    B5 --> Trends[trends.py]
    Actionable --> Report[research/date.md]
    Myth --> Report
    Report --> Digest[domain/research/date.md]
    B5 --> Digest
    C1 --> Digest
```

## Module: 분석기 (analyze_seo.py)

기계적 목록화만 수행하며, 코드 유형과 배포 가능한 웹 서피스를 분리하여 보고하고 없는 서피스는 없음으로 보고합니다.

```mermaid
graph TB
    subgraph Analyzer[analyze_seo.py]
        Iter[_iter_files<br/>node_modules / dist 등 건너뜀] --> HTML[parse_html]
        Iter --> MD[parse_content]
        Iter --> Crawler[collect_crawler_directives]
        Iter --> APIs[scan_metadata_apis]
        HTML --> Meta[_collect_meta<br/>description / robots / OG / viewport / verification]
        HTML --> Links[_collect_links<br/>canonical / hreflang]
        HTML --> LD[_collect_jsonld<br/>유형 / dateModified / 파싱 실패]
        LD --> Req[_check_required<br/>필수 속성 누락]
        HTML --> CSR[csr_shell / data_nosnippet]
        Crawler --> Robots[_classify_robots_agents<br/>학습 / 검색]
        HTML --> Group[group_web_surfaces]
        FW[detect_web_framework] --> Type[detect_code_type]
        Pkg[collect_package_metadata<br/>npm / Go / PyPI / Packagist]
    end
    Root[PROJECT_PATH] --> Iter
    Root --> FW
    Root --> Pkg
    Schema[references/jsons/<br/>schema_required.json] --> Req
    Group --> Out[JSON 출력]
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

## Module: 라이브 크롤링 (crawl_site.py)

단일 호스트를 크롤링하여 소스 코드에서 볼 수 없는 리디렉션, 404 처리, 레거시 URL, 내부 링크 그래프 등 라이브 상태를 수집합니다.

```mermaid
graph TB
    subgraph CrawlSite[crawl_site.py]
        Origin[origin] --> Robots[robots.txt]
        Robots --> Sitemaps[sitemap_urls<br/>타 호스트는 개수만 집계]
        Sitemaps --> Pages[page<br/>16개 병렬 워커]
        Sitemaps --> Comp[composition<br/>경로 접두사 비중]
        Origin --> Probes[probes<br/>missing / http / index.html<br/>slash / .html 변형]
        Legacy[--legacy URL 목록] --> Hop[hop<br/>리디렉션 체인]
        Pages --> Graph[link_graph<br/>깨짐 / 고립 / 깊이 / 리디렉션 / 일반 앵커]
        Origin --> Agent[agent_discovery<br/>Link 헤더 / api-catalog / auth.md / OAuth]
    end
    Git[git 히스토리<br/>삭제 또는 이름 변경된 페이지] --> Legacy
    Anchors[references/jsons/<br/>generic_anchors.json] --> Graph
    Probes --> R15[R15]
    Hop --> R15
    Comp --> R16[R16]
    Graph --> R20[R20]
    Agent --> R21[R21]
    Pages --> R6R19[R6 / R19]
```

## Module: 히트 측정 (trends.py)

하나의 앵커를 통해 여러 Google Trends 비교를 연결하여 서로 다른 배치의 용어들을 비교 가능하게 유지합니다.

```mermaid
graph LR
    subgraph TrendsPy[trends.py]
        Terms[용어 목록] --> Batch[배치당 앵커 + 4개 용어]
        Batch --> Explore[explore API<br/>TIMESERIES 위젯]
        Explore --> Multi[multiline API<br/>시계열]
        Multi --> Win[avg / recent12w / recent4w]
        Win --> Scale[첫 번째 배치 앵커로 척도 재조정]
        Scale --> Rows[avg 순 정렬]
    end
    Geo[--geo WW / TW] --> Batch
    Rows --> Out[JSON: geo → rows / errors]
    Out --> B5[Phase B-5 / Step 3.2]
```

## Module: 규칙 라우팅

`code_type`, `web_surfaces`, git 원격 저장소가 활성 규칙 그룹을 선택하고, 금지 작업 표가 모든 제안을 필터링합니다.

```mermaid
graph TB
    subgraph Routing[optimization_rules.md]
        In[분석 결과] --> HasWeb{web_surfaces 비어 있지 않음}
        In --> IsPkg{code_type이 library / cli}
        In --> IsGH{github.com 원격 저장소}
        HasWeb -->|예| Page[R1–R7 페이지 레이어 및 크롤러 지시문<br/>R11–R16 HTML / 색인 / AI 선호도 / favicon / 리디렉션 / 범위<br/>R19–R23 CWV / 링크 / 에이전트 탐색 / 접근성 / 업데이트 빈도]
        HasWeb -->|예 및 GSC 읽기 가능| GSC[R17 쿼리 소유권<br/>R18 색인 상태]
        IsPkg -->|예| Pkg[R8 레지스트리 페이지]
        IsGH -->|예| GH[R9 저장소 description / topics / homepage]
        Page --> Entity[R10 엔티티 일관성]
        Pkg --> Entity
        HasWeb -->|아니오 및 IsPkg| NoWeb[웹 SEO 서피스 없음 보고]
        Entity --> Filter[금지 작업 필터]
        GSC --> Filter
        GH --> Filter
        Filter --> Severity[심각도<br/>Critical / High / Medium / Low / Obsolete]
    end
    Severity --> Plan[plan/ts.md]
```

## Module: 일일 배치

페이지마다 리포트를 두고 실행할 때마다 가장 적합한 페이지만 반영하므로, 매일 업데이트되는 사이트에서도 많은 비율의 페이지가 한꺼번에 바뀌지 않습니다.

```mermaid
graph TB
    subgraph Daily[R23 일일 배치]
        Reports[pages/slug.md<br/>반영 대기] --> Eligible{관찰 중 또는 사용자 결정 필요}
        Eligible -->|예| Wait[대기열에 유지]
        Eligible -->|아니오| Rank[당일 업데이트 예정 → 심각도 → GSC 노출수]
        Used[7일 이내 변경 또는 반영된 URL] --> Quota[일일 한도<br/>7일 합계 30% 미만 유지]
        Rank --> Pick[일일 배치]
        Quota --> Pick
        Urgent[Critical / 콘텐츠 오류 / 보안 / 호환성 깨지는 변경] -->|한도 미적용| Pick
    end
    Pick --> Plan[plan/ts.md]
    Plan -->|확인 후 적용| Observe[28일간 관찰]
    Observe --> Reports
```

## Module: 도메인 저장소

한 도메인에 속하는 정보는 `{skill_dir}/.doc/{domain}/`에 저장되며, 공용 규칙 파일에는 프로젝트별 결정을 기록하지 않습니다.

```mermaid
graph TB
    subgraph Doc[skill_dir/.doc]
        Author[author.json<br/>저자 이름 / same_as]
        Shared[research/date.md<br/>Phase A 리포트]
        subgraph Domain[도메인 폴더]
            Config[config.json<br/>키워드 / 경쟁사 / one_liner / decisions]
            Digest[research/date.md<br/>Phase B / C]
            PageReports[pages/slug.md<br/>페이지 리포트 / 상태 / last_pushed]
            Plans[plan/ts.md]
            Applied[applied/ts.md]
            Analysis[analysis/<br/>gsc / ga4 / cwv / inspect / legacy]
        end
    end
    Plans -->|이전 결론| Step2[Step 2 재확인]
    Applied -->|미적용 / 수동 후속 필요| Step2
    PageReports -->|반영 대기 페이지| Plans
    PageReports -->|last_pushed| Window{28일 이상 경과}
    Window -->|예| Compare[전후 동일 기간 비교]
    Window -->|아니오| Hold[관찰 기간 부족, 판정 보류]
    Author --> R10[R10 Person sameAs]
    Config --> R9[R9 one_liner]
```

## 데이터 흐름

```mermaid
sequenceDiagram
    participant U as 사용자
    participant S as SKILL.md
    participant R as 리서치 프로토콜
    participant A as analyze_seo.py
    participant W as crawl_site.py
    participant T as trends.py
    participant D as .doc/domain
    participant P as 프로젝트 파일
    U->>S: /seo-optimize [PATH] [--plan] [--reset]
    S->>R: Phase A (또는 24시간 이내 생성된 리포트 재사용)
    R-->>S: research/date.md (필요 시 knowledge_anchors.md 갱신)
    S->>D: 이전 plan / applied / config 읽기
    S->>A: PROJECT_PATH 목록화
    A-->>S: code_type / web_surfaces / pages ...
    opt 배포된 도메인 있음
        S->>W: origin 및 레거시 URL 목록 크롤링
        W-->>S: probes / legacy / links / agent_discovery
        S->>S: GSC / URL Inspection / GA4 / PageSpeed
    end
    opt 키워드 재설계 필요
        S->>R: Phase B (B-1~B-4)
        R->>T: B-5 용어별 히트
        T-->>R: avg / recent12w / recent4w
        S->>U: 키워드, 지역성, AI 사용
        U-->>S: 답변
        S->>T: Step 3.2 문구 재측정
        S->>U: 필터링용 히트 테이블
        S->>D: config.json 기록
    end
    S->>R: Phase C 맞춤 리서치
    S->>D: 모든 페이지의 pages/slug.md
    S->>S: R23에 따라 일일 배치 선정
    S->>D: plan/ts.md (last_analyzed 갱신)
    S->>U: 계획 요약 제시
    alt --plan
        S-->>U: 중지
    else 사용자 확인
        S->>P: 항목별 적용 (git 쓰기 없음)
        S->>U: gh repo edit 전 확인
        S->>D: applied/ts.md (적용 사항 있을 때만 last_optimized 갱신)
        S->>D: pages/slug.md (반영된 페이지를 관찰 중으로 바꾸고 last_pushed 기록)
        S-->>U: 결과 + 새로 발견된 규칙
    end
```

## 상태 머신

```mermaid
stateDiagram-v2
    [*] --> Research
    Research --> Analyze: 리포트 저장 또는 재사용
    Research --> Analyze: 오프라인 (스냅샷 날짜 명시)
    Analyze --> Competitors: keyword_research 없음 / 90일 이상 / 히트 하락 / --reset
    Analyze --> LoadConfig: 키워드 유효
    Competitors --> Design
    Design --> Recheck
    Recheck --> Design: 사용자가 용어 변경
    Recheck --> TargetedResearch: 필터 통과
    LoadConfig --> TargetedResearch
    TargetedResearch --> PageReports
    PageReports --> DailyBatch: 한도 내에서 반영 대기 페이지를 순서대로 선정
    DailyBatch --> Plan
    Plan --> [*]: --plan
    Plan --> AwaitConfirm
    AwaitConfirm --> Apply: 사용자 확인
    AwaitConfirm --> [*]: 사용자 거부
    Apply --> Verify
    Verify --> [*]
```
