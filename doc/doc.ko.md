# seo-optimize - 문서

최종 업데이트: 2026-12-30

> [README](./README.ko.md)로 돌아가기

## 사전 요구 사항

- `SKILL.md` 스킬을 로드하고 셸 명령을 실행할 수 있는 에이전트 하네스
- 하네스 내의 웹 검색, WebFetch 및 대화형 선택 도구 (예: `AskUserQuestion`)
- Python 3.10 이상 (세 스크립트 모두 표준 라이브러리만 사용)
- 아웃바운드 네트워크 접근 (Step 1 리서치, Phase B 경쟁사 리서치, 라이브 크롤링, Google Trends 모두 실제 요청 수행)
- 인증된 `gh` CLI (Phase B-2는 `gh api`로 고스타 저장소 검색, R9은 `gh repo view`로 현황 조회 후 사용자 동의 시 `gh repo edit` 실행)
- 선택 사항: 하네스 내 읽기 전용 Search Console 및 GA4 도구 (GSC 목록화, URL Inspection, R17, R18 및 전환 분석 활성화)

네트워크 접근이 불가능할 경우 스킬은 조용히 재사용하지 않고 이번 실행이 `knowledge_anchors.md` 스냅샷 날짜에 의존함을 명시합니다.

## 설치

`<skills-dir>`은 하네스가 스캔하는 스킬 디렉터리입니다.

### GitHub에서 클론

```bash
git clone https://github.com/agenvoy/skill-seo-optimize.git \
    <skills-dir>/seo-optimize
```

### 설치 확인

```bash
ls <skills-dir>/seo-optimize/SKILL.md
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py . > /dev/null && echo ok
```

하네스에서 `/seo-optimize`로 호출합니다.

## 설정

모든 출력은 스킬 수준 `{skill_dir}/.doc/`에 도메인별 폴더로 저장되며 프로젝트 내부에는 아무것도 기록되지 않습니다.

### 출력 구조

```
{skill_dir}/.doc/
├── author.json                     # 저자 이름 및 same_as, 도메인 간 공유
├── research/{yyyy-MM-dd}.md        # Phase A 리포트, 생성 후 24시간 이내 재사용
└── {domain}/
    ├── config.json                 # 키워드, 경쟁사, one_liner, decisions, last_analyzed / last_optimized
    ├── research/{yyyy-MM-dd}.md    # Phase B / C 다이제스트
    ├── pages/{slug}.md             # 페이지당 1개: 상태, 수정 대기 항목, 반영 기록
    ├── plan/{yyyy-MM-dd_HH-mm}.md
    ├── applied/{yyyy-MM-dd_HH-mm}.md
    └── analysis/                   # GSC / GA4 / CWV / URL Inspection 요약 및 레거시 URL 목록
```

| 항목 | 규칙 |
|------|------|
| `{domain}` | 호스트명의 `.`을 `-`로 치환: `https://docs.example.com` → `docs-example-com` |
| 도메인 출처 | 사용자 제공 URL → `robots.txt`의 `Sitemap:`, 기존 canonical, `wrangler.toml` → GitHub 저장소 `homepageUrl`, 웹 서피스가 있는데 해석되지 않으면 질문 |
| 웹 서피스가 없는 패키지 | 질문 없이 폴더명은 `github-com-{owner}-{repo}` |
| 서브도메인 | 명시되지 않으면 apex 도메인만 분석, 각 서브도메인은 별도 폴더 사용 |

### 저자 프로필 (`author.json`)

R10 Person 노드에 필요한 `sameAs` 목록. 없을 경우 한 번만 질문하여 기록합니다.

```json
{
  "author_name": "Jane Doe (王小明)",
  "author_name_zh": "王小明 (Jane Doe)",
  "author_url": "https://example.com/",
  "same_as": ["https://example.com/", "https://github.com/janedoe"]
}
```

### 도메인 타깃 설정 (`config.json`)

Step 3에서 경쟁사와 히트를 바탕으로 키워드를 설계하고 질문한 뒤 이 파일에 기록합니다. 이후 실행 시 불러와 한 줄로 재확인하며 `--reset`으로 초기화해 재설계합니다.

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

| 필드 | 출처 | 설명 |
|------|------|------|
| `primary_keywords` / `secondary_keywords` | Step 3 프롬프트 | 후보는 소스 내 기능, Phase B 출처 2개 이상, B-5 히트 데이터가 필요하며 검색량이 없는 용어는 제외 |
| `locales` | 실제 언어 버전 | 존재하는 언어 버전으로 채움 |
| `locale_policy` | 고정값 | `per-language-full`: 모든 언어를 동일한 비중으로 완전 최적화 |
| `engines` | 고정값 | Google 검색, AI Overviews 및 AI Mode, ChatGPT, Perplexity, Claude |
| `has_physical_location` | 프롬프트 | `true`일 경우 `LocalBusiness` 스키마 및 GBP 권장 사항 트리거 |
| `domain` | 도메인 출처 규칙 | 웹 서피스가 없는 패키지에서는 생략 |
| `keyword_research` | Phase B 실행일 | 90일 이상 경과 시 Phase B 재실행 |
| `keyword_volume` | Step 3.2 | 기본 키워드별 앵커, geo, 측정값. `recent4w`가 기록값의 50% 미만으로 떨어지면 Phase B 재실행 |
| `competitors` | B-4 | `same` 또는 `opposite` 배포 유형이 표시된 경쟁사 |
| `decisions` | 사용자 또는 호출자 지시 | 확정된 사이트 결정 사항. Step 3은 이를 건너뛰며 계획도 이와 충돌하지 않음 |
| `one_liner` | Step 4 (R9 경유) | README 요약문, GitHub 저장소 description, topics의 단일 출처 |
| `ai_usage` | 프롬프트 (R13) | AI 학습, AI 실시간 입력, 검색 사용 허용 또는 거부 |
| `last_analyzed` / `last_optimized` | Step 4 / Step 6 | 도메인 간 리뷰 기준. 28일 관찰 기간은 `pages/{slug}.md`의 `last_pushed`부터 페이지별로 계산 |

### 고정 기본값 (질문하지 않음)

| 항목 | 고정값 | 영향 |
|------|--------|------|
| 지역 / 언어 | 각 언어 버전 완전 최적화 | 각 언어가 자체 title, description, JSON-LD, `og:locale` 작성. `en` 히트는 전 세계, `zh`는 대만 기준 측정 |
| 대상 엔진 | 전체 | OAI-SearchBot은 HTML 전용 파서이므로 "초기 HTML 내 주요 콘텐츠 포함"이 항상 최우선 순위이며 CSR 전용 사이트는 Critical |

## 사용법

### 기본

```bash
/seo-optimize
```

현재 디렉터리에 대해 전체 흐름을 실행합니다: 리서치 → 분석 → 경쟁사 → 키워드 설계 → 히트 재확인 → 맞춤 리서치 → 페이지 리포트 → 일일 배치 → 계획 → 확인 → 적용 → 검증.

### 계획만 생성

```bash
/seo-optimize --plan
```

Step 4에서 중지하고 프로젝트 파일을 건드리지 않은 채 `{skill_dir}/.doc/{domain}/plan/{yyyy-MM-dd_HH-mm}.md`와 `pages/`의 페이지 리포트를 작성합니다.

### 프로젝트 지정 및 초기화

```bash
/seo-optimize ./my-site --reset
```

도메인의 `config.json`을 초기화하고 Phase B를 다시 실행하여 키워드를 재설계합니다. `domain`, `ai_usage` 등 기존 필드는 다시 묻지 않고 유지됩니다.

### 다른 흐름에서 호출

```bash
/seo-optimize /path/to/project
```

호출자가 아니라 Step 2 탐지 결과가 범위를 결정합니다. `github.com`의 `origin`은 항상 R9을 검사하고, 비어 있지 않은 `web_surfaces`는 페이지 레이어와 크롤러 지시문을 검사하며, `library` / `cli`의 `code_type`은 R8과 R10을 검사합니다. 호출자가 직접 생성한다고 밝힌 파일은 검사만 하고 수정하지 않으며 수정 항목은 "호출자에게 전달"로 표시합니다. 호출자도 계획의 일일 배치와 사이트 전체 항목만 적용합니다.

### 분석기 수동 실행

```bash
python3 <skills-dir>/seo-optimize/scripts/analyze_seo.py ./my-site \
    | jq '{code_type, web_surfaces, crawler_directives}'
```

경로가 없으면 `{"error": "Path does not exist: ..."}`를 출력하고, 인수가 없으면 사용법을 출력한 뒤 종료 코드 `1`로 종료합니다.

### 라이브 사이트 크롤링

```bash
git log --diff-filter=D --name-only --format= -- 'public/*.html' \
    | sed 's#^public/##' > legacy.txt
python3 -I <skills-dir>/seo-optimize/scripts/crawl_site.py https://example.com \
    --legacy legacy.txt --limit 500 \
    | jq '{status_counts, probes, legacy, broken: .links.broken_links}'
```

`http://` / `https://`가 없는 origin은 `[Invalid] origin: ...`을 출력하고 종료 코드 `1`로 종료하며, 읽을 수 없는 레거시 목록은 `[Not found] legacy: ...`를 출력합니다.

### 키워드 히트 측정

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

각 배치는 최대 4개 용어와 앵커를 포함하며 배치는 앵커를 통해 하나의 척도로 재조정됩니다. 속도 제한에 걸린 배치는 나머지 실행을 중단하지 않고 `errors`에 기록됩니다.

## CLI 참조

### 슬래시 명령 매개변수

| 매개변수 | 기본값 | 설명 |
|----------|--------|------|
| `PROJECT_PATH` | 현재 디렉터리 | 프로젝트 루트 |
| `--plan` | — | 계획만 생성하고 파일은 수정하지 않음 |
| `--reset` | — | `{skill_dir}/.doc/{domain}/config.json` 초기화 및 키워드 재설계 |

### 스크립트

| 스크립트 | 구문 | 설명 |
|----------|------|------|
| `analyze_seo.py` | `analyze_seo.py <project_path>` | 로컬 소스를 JSON으로 목록화 |
| `crawl_site.py` | `crawl_site.py <origin> [--legacy FILE] [--limit N]` | 단일 호스트 크롤링, `--limit` 기본값은 `2000` |
| `trends.py` | `trends.py --anchor TERM [--geo G1,G2] [--time T] [--hl HL] TERM...` | Google Trends 상대 히트, `--geo` 기본값 `US` (전 세계는 `WW`), `--time`은 `today 12-m`, `--hl`은 `en-US` |

### 워크플로우

| Step | 이름 | 출력 / 동작 |
|------|------|-------------|
| 1 | 리서치 | 24시간 이내 생성된 리포트 재사용, 없으면 Phase A: A-1 12개 쿼리, A-2 5개 1차 출처 라이브 수집, A-5 표준 추적, 필요 시 `knowledge_anchors.md` 갱신 |
| 2 | 분석 | 이전 plan / applied 읽기, `analyze_seo.py` 목록화, 배포된 도메인이 있으면 `crawl_site.py`·PageSpeed Insights·GSC / URL Inspection / GA4 실행, 대상을 조사하고 Step 1 리포트와 대조 |
| 2.5 | 경쟁사 | Phase B: B-1 첫 페이지, B-2 GitHub 고스타 저장소, B-3 Hacker News, B-4 경쟁사 용어, B-5 히트 |
| 3 | 설계 | 히트 × 경쟁사 중복 × 소스 기능으로 후보 설계, 키워드·지역성·AI 사용 여부 질문 |
| 3.2 | 재확인 | title / description / H1에 들어갈 문구 재측정 및 사용자 필터링 |
| 3.5 | 맞춤 리서치 | Phase C: 지역성 및 대상 엔진별 추가 쿼리 |
| 4 | 계획 | `CHANGELOG.md` 호환성 깨지는 변경 및 R1–R23 대조, 페이지별 리포트 생성 또는 갱신, 일일 배치 선정, 계획 작성 및 제시 후 확인 대기 |
| 5 | 적용 | 목록에 있고 거부되지 않은 항목만 일일 배치 페이지와 사이트 전체 항목에 한해 적용 |
| 6 | 검증 | applied 리포트 및 자가 점검 목록 작성, 반영된 페이지를 관찰 중으로 변경, 응답 끝은 "새로 발견된 규칙" 표 |

### 리서치 출처 등급

| Tier | 출처 | 신뢰도 |
|------|------|--------|
| 1 | `developers.google.com/search`, Search Central Blog, `web.dev`, OpenAI / Anthropic / Perplexity 크롤러 문서, `schema.org` | 최상, 다른 모든 등급을 덮어씀 |
| 2 | SE Ranking / Ahrefs / Semrush / Whitespark 데이터 연구, GEO 논문 | 높음, 표본 크기와 날짜 필수 |
| 3 | Search Engine Land, Search Engine Journal, 기명 컨설턴트 | 중간, 보조 참고용 |
| 4 | AEO / GEO SaaS 벤더 가이드 | 기본 불신 (이해 상충) |

### 표준 추적 (A-5)

| 출처 | 추적 항목 |
|------|-----------|
| IANA well-known URIs 레지스트리 | 새 AI / agent / MCP 접미사 및 상태 변경 |
| IETF aipref, webbotauth | 초안 버전, WGLC, RFC 진행 상황 |
| llmstxt.org, Cloudflare Content Signals | 명세 버전 및 구문 |
| MCP Server Card, auth.md, Cloudflare Agent Readiness | well-known 경로, 필수 엔드포인트, 점검 항목 |
| Google / OpenAI / Anthropic 크롤러 페이지, Bing Webmaster Blog | `Content-Usage`, Content-Signal, TDMRep, llms.txt 지원 선언 여부 |

### 분석기 출력 JSON (`analyze_seo.py`)

| 필드 | 설명 |
|------|------|
| `code_type` | `library` / `cli` / `web-app` / `docs-site` / `static-site` / `unknown` |
| `web_surfaces` | `public` / `dist` / `docs` 등으로 그룹화된 배포 가능 사이트 (`root`, `page_count`, `has_index`, `kind`) |
| `web_framework` | 설정 파일에서 탐지: `next`, `astro`, `nuxt`, `sveltekit`, `docusaurus`, `mkdocs`, `hugo`, `jekyll`, `vitepress`, `gatsby`, `remix`, `vite` |
| `deploy_targets` | 루트에 있는 배포 설정 (`wrangler.toml`, `vercel.json`, `netlify.toml`, `Dockerfile` 등) |
| `git_remote` | `.git/config`의 첫 번째 원격 URL |
| `package_metadata` | npm / Go module / PyPI / Packagist 이름, 설명, 키워드 |
| `crawler_directives` | robots.txt, user-agent, 차단된 학습 및 검색 봇, `Sitemap:` 지시문, sitemap 파일 및 생성기, llms.txt, manifest |
| `metadata_apis` | 메타데이터 작성 위치 (Next `metadata`, `useSeoMeta`, `useHead`, `<svelte:head>`, Helmet, 인라인 JSON-LD, hreflang) 및 IndexNow 호출 |
| `pages` | HTML 페이지별: title 및 표시 너비, description 및 표시 너비, canonical, lang, robots, OG, Twitter, JSON-LD 유형 / 파싱 실패 / `dateModified` / `jsonld_missing` / `jsonld_no_rich_result`, `viewport`, `data_nosnippet`, `site_verification`, `csr_shell`, hreflang, h1, h2 수, 단어 수 (최대 200) |
| `contents` | Markdown 파일별: frontmatter title / description / keywords, h1, 단어 수 (최대 200) |

title과 description 길이는 표시 너비(CJK 및 전각 문자는 2, 기타는 1)로 계산됩니다. `jsonld_missing`은 `references/jsons/schema_required.json`의 Google 리치 결과 필수 속성을 따르며, `csr_shell`은 빈 SPA 마운트 지점만 있고 50단어 미만일 때 `true`입니다.

### 크롤러 출력 JSON (`crawl_site.py`)

| 필드 | 설명 |
|------|------|
| `robots_txt`, `sitemaps`, `sitemap_url_count` | robots.txt 상태 및 본문, sitemap 출처 및 URL 수 |
| `foreign_hosts_in_sitemaps` | 인덱스 내 다른 호스트의 sitemap (개수만 세고 크롤링하지 않음) |
| `status_counts` | HTTP 상태별 페이지 수 |
| `composition` | 경로 접두사별 sitemap URL 비중 (상위 10개) |
| `probes` | `missing_page`, `http_root`, `index_html`, `slash_variant`, `html_variant`의 리디렉션 체인 |
| `legacy` | 각 레거시 URL의 리디렉션 체인 |
| `links` | 내부 링크 그래프: 깨진 링크, 고립 페이지, 깊이 4 이상, 리디렉션 대상 링크, 일반 앵커 (`references/jsons/generic_anchors.json`), 인링크 분포 |
| `agent_discovery` | 홈 Link 헤더, `/.well-known/api-catalog`, `/auth.md`, OAuth 메타데이터, `/openapi.json` |
| `pages` | 페이지별 `<head>` 목록화 (`viewport`, `jsonld_missing`, `depth`, `inlinks` 포함) |

### 규칙 라우팅

| 상황 | 활성 규칙 |
|------|-----------|
| 비어 있지 않은 `web_surfaces` | R1–R7, R10–R23 |
| `code_type`이 `library` 또는 `cli` | R8, R10 |
| `git remote`가 `github.com` | `code_type`이나 웹 서피스 유무와 무관하게 R9 |
| 둘 다 해당 | 모두 적용 (양쪽의 설명과 키워드를 일관되게 유지) |
| 웹 서피스가 없는 `library` / `cli` | 웹 SEO 서피스 없음을 보고하고 R8과 R10만 적용 (GitHub에서는 R9 포함) |

### 규칙 목록

| 규칙 | 범위 | 트리거 |
|------|------|--------|
| R1 | Title | 비어 있음, 표시 너비 > 60, 중복, 기본 키워드 누락, 페이지 내용과 불일치, GSC 의도 격차, 정의 페이지는 질문형 가능 |
| R2 | Meta description | 누락, 표시 너비 > 160, 사이트 전체 중복, title과 동일, 페이지에 없는 내용 설명 |
| R3 | Canonical / robots meta / lang / hreflang | canonical 누락 또는 오류, `lang` 누락, 의도치 않은 `noindex`, hreflang 누락 또는 상호 참조 불일치 |
| R4 | Open Graph / Twitter Card | `og:title` / `og:description` / `og:image` / `og:url` 중 하나라도 누락 |
| R5 | 제목 계층 | h1 개수 ≠ 1, h1과 title의 불일치, 긴 페이지에 h2 누락, 본문과 내비게이션 구분 불가 |
| R6 | JSON-LD | 스키마와 일치하는 콘텐츠이나 미마크업, 파싱 실패, 필수 속성 누락, `dateModified` 누락 |
| R7 | robots.txt / sitemap / llms.txt | 검색 봇 차단, sitemap 누락 또는 불일치, llms.txt 없는 웹 서피스 |
| R8 | 패키지 레지스트리 페이지 | 빈 description 또는 키워드 누락, 빈 keywords |
| R9 | GitHub 저장소 및 README | `one_liner`와 동기화되지 않은 description, topics, homepage |
| R10 | 엔티티 일관성 | 프로젝트명·저자명 불일치, Person `sameAs`에 `author.json` 항목 누락 |
| R11 | 초기 HTML | `csr_shell`이 `true` |
| R12 | 색인 제출 및 측정 | GSC / Bing Webmaster Tools 미인증, IndexNow 없는 배포 파이프라인 |
| R13 | AI 사용 선호도 | 구현 가능한 A12 메커니즘 미선언 또는 구식 구문 |
| R14 | Favicon | 누락, 1:1 비율 아님, 48x48 미만 또는 SVG만 있음 |
| R15 | URL 마이그레이션 및 리디렉션 | 없는 경로가 3xx 반환, 다중 홉 또는 302 / 307, 레거시 URL의 홈 리디렉션 |
| R16 | 색인 범위 | 비주요 접두사가 sitemap의 30% 이상 차지, 빈약한 템플릿, 색인 가능한 사용자 생성 페이지 |
| R17 | 쿼리 소유권 | 하나의 쿼리 노출 중 2개 이상 URL이 각각 20% 이상 차지 |
| R18 | 색인 상태 | URL Inspection 미색인, Google 선택 canonical 불일치, 차단됨, `lastmod` 이전 크롤링 |
| R19 | Core Web Vitals 및 모바일 | CrUX LCP / INP / CLS p75 임계값 초과, viewport 누락 |
| R20 | 내부 링크 | 깨진 링크, 고립 페이지, 깊은 페이지, 리디렉션 링크, 일반 앵커 |
| R21 | 에이전트 탐색 | 존재하지 않는 리소스를 가리키거나 실제 API / OAuth와 불일치하는 Link 헤더, API Catalog, auth.md |
| R22 | 에이전트 접근성 | 이름이 없는 버튼, 링크, 이미지 |
| R23 | 업데이트 범위와 빈도 | 사이트 전체가 공유하는 버전 문자열, 버전별 복제 페이지, 최근 7일 `lastmod`인 URL이 30% 이상, `ETag` 없는 HTML. 일일 배치는 매 실행마다 적용 |

### 일일 배치

| 항목 | 규칙 |
|------|------|
| 7일 상한 | `max(1, ceil(N × 0.3) − 1)`, N은 sitemap 내 해당 호스트의 URL 수 |
| 일일 한도 | `min(ceil(7일 상한 ÷ 7), 7일 상한 − 최근 7일간 변경 또는 반영된 URL 수)`, 최솟값 0 |
| 선정 순서 | 당일 업데이트 예정 페이지 → 심각도가 높은 페이지 → GSC 노출수가 많은 페이지 |
| 제외 | 반영 후 28일 미만, 사용자 결정 필요, 삭제된 페이지 |
| 한도 예외 | Critical 항목, 콘텐츠 오류, 보안, 호환성 깨지는 변경 |
| 날짜 | 배치 중 보이는 본문이 바뀐 페이지만 날짜와 `lastmod`를 갱신하고 IndexNow에 제출 |

**트래픽 냉각 위험:** 짧은 기간에 많은 페이지의 `lastmod`와 날짜를 바꾸면 사이트 전체 트래픽이 한동안 식을 수 있습니다. 이는 사용자의 관찰이며 Google이 명시한 규칙이 아닙니다. Google은 큰 변경을 다시 크롤링하는 동안 순위가 변동할 수 있다는 점과 `lastmod`는 정확성이 검증될 때만 사용한다는 점만 밝히고 있습니다. 30% 기준과 일일 한도는 이 스킬이 자체적으로 정한 값입니다.

### 크롤러 분류

| 분류 | User-agent | 차단 시 영향 |
|------|------------|--------------|
| 학습형 | `GPTBot`, `ClaudeBot`, `Google-Extended`, `Applebot-Extended`, `Meta-ExternalAgent`, `Bytespider`, `CCBot`, `anthropic-ai`, `cohere-ai`, `Amazonbot` | 학습만 옵트아웃하며 인용에는 영향 없음 |
| 검색형 | `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`, `Googlebot`, `Bingbot`, `Applebot`, `DuckAssistBot` | 해당 엔진에서의 인용 자격을 상실 |
| 사용자 트리거형 | `Google-Agent`, `ChatGPT-User`, `Perplexity-User`, `Claude-Agent` | 대부분 robots.txt를 무시하므로 CDN / WAF에서 처리 (`Claude-User`는 준수) |

`User-agent: *`에 `Disallow: /`가 설정되면 학습형과 검색형 봇을 모두 차단한 것으로 간주됩니다. `Google-Extended`는 AI Overviews / AI Mode에 영향을 미치지 않습니다.

### 심각도

| 수준 | 기준 |
|------|------|
| Critical | 페이지 색인 또는 인용 불가: 사이트 전체 Disallow, 실수로 넣은 noindex, 검색 봇 차단, 잘못된 canonical, CSR에만 있는 본문 |
| High | 주요 페이지의 title / description / h1 누락, JSON-LD 파싱 실패, hreflang 없는 다국어 사이트, 깨진 링크, 고립 페이지, Google 선택 canonical 불일치, 나쁜 CWV 또는 viewport 누락 |
| Medium | sitemap 누락, OG 누락, 뒤섞인 제목 계층, 빈 레지스트리 메타데이터, 미인증 GSC / BWT, `dateModified` 없는 콘텐츠 페이지 |
| Low | 길이 초과, 일관성 없는 엔티티 이름, `Sitemap:` 지시문 누락 |

구식 매개변수와 관련된 항목은 항상 Low 뒤의 "구식 매개변수" 섹션에 배치됩니다.

### 금지된 작업

| 안티패턴 | 이유 |
|----------|------|
| 키워드 스터핑 또는 페이지에서 다루지 않는 히트 용어를 title / description에 삽입 | 스팸 신호이며 Google이 해당 title을 재작성함 |
| 쿼리 변형을 위한 대량 유사 페이지 생성 | 대규모 콘텐츠 악용 (Scaled content abuse) |
| 페이지에 없는 콘텐츠 마크업 (가짜 FAQ, 평점, 저자) | 구조화된 데이터 스팸 |
| llms.txt가 SEO / AI 가시성을 높인다고 주장 | 공식 입장과 모순 |
| 순위나 트래픽 상승 약속 | 검증 불가 |
| 웹 서피스가 없는 프로젝트에 페이지 수정 제안 | 환각 |
| 확인 없이 `noindex`, robots.txt 차단, 원격 저장소 메타데이터 변경 | 눈에 보이는 결과를 초래하는 운영 결정 |
| 콘텐츠 변경 없이 날짜 갱신 | 최신성 조작 |
| 외부 언급 구매 또는 자작 유포 | 비진정성 언급은 도움이 되지 않으며 미공개 유료 배치는 정책 위반 |
| "GEO 트릭"으로 콘텐츠 재작성 | 안정적인 플랫폼 간 인과 증거 없음 |
| user-agent에 따라 AI 봇에 다른 콘텐츠 제공 | 클로킹 |
| 근거 없는 "테스트됨" 또는 "검증됨" 주장 | Google은 AI 출력에 대한 사람의 검토를 요구 |

### 적용 경계

| 항목 | 동작 |
|------|------|
| 계획 외 변경 | 절대 불가 |
| 일일 배치 외 페이지 | 콘텐츠, 날짜, `lastmod`를 바꾸지 않고 수정 항목은 페이지 리포트에 유지 |
| "사용자 결정 필요" 표시 항목 | 응답 전까지 손대지 않음 |
| `gh repo edit` | `AskUserQuestion`으로 전체 명령을 제시해 질문, 동의 시에만 실행 후 `gh repo view`로 검증 |
| 빌드 산출물 | 직접 수정하지 않고 소스를 고쳐 재빌드 |
| 생성기 또는 호출자 관리 파일 | 수정하지 않고 규칙 ID 및 권장값과 함께 "호출자에게 전달"로 기재 |
| git | `commit` / `push` / `tag` 절대 실행 안 함 |
