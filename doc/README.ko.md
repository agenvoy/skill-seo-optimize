최종 업데이트: 2026-12-07

> [!NOTE]
> 이 README는 [SKILL](https://github.com/agenvoy/skill-readme-generate)로 생성되었습니다.<br>
> 이 skill의 구현은 모두 agent에 의해 생성되었으며, 개발자는 input / output만 조정했습니다.

***

<p align="center">
<strong>SEO AND AEO GROUNDED IN THIS SEASON'S RESEARCH!</strong>
</p>

<p align="center">
<a href="../LICENSE"><img src="https://img.shields.io/github/license/agenvoy/skill-seo-optimize?include_prereleases&style=for-the-badge" alt="License"></a>
</p>

<p align="center">
<a href="../README.md">English</a> · <a href="./README.zh.md">繁體中文</a> · <a href="./README.ja.md">日本語</a> · <strong>한국어</strong>
</p>

***

> 필수 1차 출처 리서치, 경쟁사 키워드 히트, 라이브 사이트 감사를 갖춘 Python 기반 Claude Code용 AI SEO 스킬

## 목차

- [기능](#기능)
- [아키텍처](#아키텍처)
- [라이선스](#라이선스)
- [Author](#author)

## 기능

> `/seo-optimize [PROJECT_PATH] [--plan] [--reset]` · [문서](./doc.ko.md)

- **필수 1차 출처 리서치** — 최근 3일 이내의 리포트가 없으면 12개 쿼리를 병렬 실행하고 Google, OpenAI, Anthropic 문서와 IETF 및 IANA 표준 상태를 라이브로 가져와 공식 출처에 의해 뒤집힌 주장을 미신 열로 옮기며, 마지막에 새로 발견된 규칙 표로 마무리합니다.
- **경쟁사 기반 키워드 히트** — 인기순으로 최소 3개의 경쟁사를 선정하고 언어별 10개 이상의 용어를 수집하며, 하나의 앵커로 배치 간 Google Trends 히트를 정규화하고 검색량이 없는 용어를 즉시 제외한 뒤 제목에 들어갈 문구를 재측정해 사용자 필터링을 거칩니다.
- **서피스 인식 R1–R21 라우팅** — 분석기가 코드 유형과 배포 가능한 웹 서피스를 분리하여 목록화하므로 사이트가 없는 라이브러리나 CLI에는 꾸며낸 페이지 수정 대신 레지스트리, GitHub 저장소, 엔티티 일관성 작업만 적용합니다.
- **라이브 크롤링 및 필드 데이터** — 배포된 사이트의 sitemap, 리디렉션, 404 프로브, git 히스토리에서 파생된 레거시 URL, 내부 링크 그래프를 크롤링하고 Search Console, GA4, CrUX에서 보호 대상 페이지를 표시하며 마지막 최적화 후 28일 이내 또는 코어 업데이트 중에는 효과 판정을 보류합니다.
- **확인 게이트가 있는 도메인별 저장소** — 리서치, 설정, 계획, 결과는 스킬 디렉터리의 도메인별 폴더에 저장되며 규칙 ID가 포함된 계획은 수정 전 확인을 기다리고 `gh repo edit`는 동의 후에만 실행되며 git 쓰기는 전혀 발생하지 않습니다.

## 아키텍처

> [전체 아키텍처](./architecture.ko.md)

```mermaid
graph TB
    User[사용자] -->|/seo-optimize| Skill[SKILL.md<br/>오케스트레이션]
    Skill --> Research[리서치 프로토콜<br/>Phase A / B / C]
    Research --> Anchors[knowledge_anchors.md<br/>입장 스냅샷]
    Skill --> Analyze[analyze_seo.py<br/>소스 목록화]
    Skill --> Crawl[crawl_site.py<br/>라이브 크롤링]
    Research --> Trends[trends.py<br/>키워드 히트]
    Analyze --> Rules[optimization_rules.md<br/>R1–R21 라우팅]
    Crawl --> Rules
    Trends --> Rules
    Rules --> Plan[계획 파일<br/>확인 대기]
    Plan --> Apply[적용 + 결과 리포트]
```

## 라이선스

이 프로젝트는 [MIT LICENSE](../LICENSE)에 따라 라이선스가 부여됩니다.

## Author

Just [open an issue](https://github.com/agenvoy/skill-seo-optimize/issues/new) to share an idea.

<a href="https://github.com/agenvoy/skill-seo-optimize/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=agenvoy/skill-seo-optimize&cache_bust=2026-12-07" alt="skill-seo-optimize contributors" />
</a>

***

©️ 2026 [Pardn Chiu (邱敬幃)](https://www.linkedin.com/in/pardnchiu)
