# Luke Wiki — 규칙

Karpathy의 LLM Wiki 구조(원본 → 위키 → 규칙)를 그대로 따르되, 두 가지를 더한다.

1. **시간**: 모든 정보는 언제 저장됐는지, 내 생각은 언제 적었는지 남긴다.
2. **내 생각**: 원본마다 Luke가 직접 쓴 시각을 붙인다. 이 위키의 존재 이유다.

그리고 그 위에 LLM이 관리하는 **추상 레이어**(인물·조직 그래프 + 개념 계층)를 둔다.

## 폴더

```
Luke_wiki/
├── CLAUDE.md            # 이 파일
├── README.md
├── raw/                 # 원본 (불변): 유튜브·팟캐스트 자막, 논문 PDF, 기사 저장본
├── _templates/          # note.md · entity.md · concept.md (Obsidian Templates 폴더)
├── wiki/
│   ├── index.md         # 전체 목록 (노트 시간순 · 인물·조직 · 개념 계층)
│   ├── log.md           # 작업 이력 (최신이 위)
│   ├── notes/           # 정보 레이어 — 원본 1개 = 노트 1개
│   ├── entities/        # 추상 레이어 — 사람·조직·모델·제품
│   ├── concepts/        # 추상 레이어 — 개념과 범주 (parent로 계층 연결)
│   └── news/            # 루틴 자동 수집 영역 (아래 '루틴 영역' 참고). 이 위키의 지식이 아니다
├── archive/             # 2026-12-01 이전 위키 (읽기 전용). archive/README.md 참고
└── scripts/validate_vault.py
```

## 절대 규칙

1. **`## 내 생각`은 Luke만 쓴다.** LLM은 이 섹션을 쓰거나 고치거나 요약해 옮기지 않는다.
   LLM이 쓰는 모든 문장은 3인칭이다. "내 판단", "나는 ~라고 본다"를 LLM이 쓰지 않는다.
2. **내 생각이 비어 있는 노트는 받지 않는다.** 한 줄이어도 된다. 비어 있으면 ingest 전에 Luke에게 묻는다.
3. **내 생각은 덮어쓰지 않고 날짜별로 쌓는다.** 생각이 바뀌면 새 날짜 소제목 아래 추가한다.
4. **`raw/`는 수정하지 않는다.** 노트의 요약은 raw 원본에 근거해서만 쓴다.
   원본 없이 쓴 내용은 `> [!warning]`으로 표시한다.
5. **추상 레이어(entities, concepts)에 내 생각을 옮겨 적지 않는다.** 해당 노트로 링크만 건다.
6. **`archive/`는 고치지 않는다.** 근거로 링크할 수는 있지만 그 위에 쌓지 않는다.
   옛 내용 중 지금도 동의하는 것은 Luke가 새 노트의 `## 내 생각`으로 다시 쓴다.

## 노트 (`wiki/notes/`)

- 파일명: `YYYY-MM-DD 제목.md` (날짜 = captured)
- frontmatter: `captured`(필수, 위키에 저장한 날), `consumed`(실제로 보고 읽은 날, 모르면 비움),
  `kind`, `source`, `raw`, `people`, `orgs`, `concepts`
- 섹션: 한 줄 요약(LLM) → 핵심 내용(LLM) → 내 생각(Luke) → 연결(LLM)

## 추상 레이어

### 페이지를 만드는 기준 (폭증 방지)

다음 중 하나일 때만 `entities/` 또는 `concepts/`에 파일을 만든다.
- 노트의 **중심 대상**이다 (인터뷰이, 진행자, 논문이 제안하는 개념 등)
- **2개 이상의 노트**에서 언급된다
- Luke가 만들어 달라고 했다

그 외에는 노트에서 `[[이름]]` 링크만 건다. 파일이 없어도 Obsidian 그래프에는 빈 노드로 보이고,
기준을 넘는 순간 파일을 만든다.

### 인물·조직 (`wiki/entities/`)

- `type`: person | org | model | product
- `aliases`로 같은 대상의 다른 표기를 묶는다 (Dario, 다리오 아모데이 …). 새 페이지를 만들기 전에 aliases를 검색해 중복을 막는다.
- **관계**: 종류를 미리 정하지 않는다. `- [[대상]] — 관계 설명 (출처: [[노트]], 날짜)` 한 줄씩.
- **주장·입장**: 시간순. 사람의 주장은 바뀌므로 언제 한 말인지(발언 시점)를 앞에 쓴다.

### 개념 (`wiki/concepts/`)

- 계층은 **폴더가 아니라 `parent` 링크**로 표현한다. 부모는 여러 개일 수 있다 (트리가 아니라 그물).
- 범주(예: AI 아키텍처)도 개념 페이지다. `kind: category`로 표시한다.
- 범주는 미리 만들지 않는다. 같은 부모를 가질 만한 개념이 3개쯤 모이면 LLM이 범주를 **제안**하고 Luke가 정한다.
- 부모 페이지의 `## 하위 개념`은 LLM이 자식들의 `parent`를 보고 맞춰 둔다.

## 작업

### Ingest (새 원본이 들어올 때)

1. 원본을 `raw/`에 저장한다 (자막·PDF가 없으면 URL만이라도 노트에 남긴다).
2. Luke의 생각이 있는지 확인한다. 없으면 묻고 멈춘다.
3. `_templates/note.md`로 노트를 만든다. 요약은 원본 근거로만.
4. `people`·`orgs`·`concepts`를 채우고, 페이지 생성 기준을 넘는 대상만 파일을 만들거나 갱신한다.
   - 인물: 관계·주장에 이 노트를 출처로 한 줄 추가
   - 개념: `## 등장한 노트`에 추가, 필요하면 `parent` 연결
   - 둘 다 `## 내 생각이 담긴 노트`에 이 노트 링크 추가
5. `wiki/index.md`, `wiki/log.md`를 갱신한다.
6. `python scripts/validate_vault.py`로 구조를 확인한다.

### Query (질문할 때)

1. 관련 인물·개념 페이지에서 시작해 노트로 내려간다.
2. 답할 때 **원본이 말한 것**과 **Luke가 생각한 것**을 섞지 않고 나눠서 보여 준다.
3. 방향 점검을 요청받으면 `## 내 생각` 섹션들만 날짜순으로 모아 읽는다. 동의해 주는 쪽으로 기울지 말고,
   생각끼리 모순되는 곳, 한쪽 출처에만 기대는 곳, 오래 다루지 않은 주제를 반드시 함께 짚는다.

### Lint (점검)

- 내 생각이 비어 있는 노트
- `captured`가 없는 노트
- aliases가 겹치는 중복 인물·개념 페이지
- 부모의 `## 하위 개념`과 자식의 `parent`가 어긋난 곳
- 페이지 생성 기준을 넘었는데 파일이 없는 링크

## 루틴 영역 (`wiki/news/`)

`Indicator_dashboard`의 루틴(`daily-market-analysis`, `market-research`)이 매일 자동으로 쓰는 격리 영역이다.
대시보드가 이 경로를 계약처럼 읽으므로 **경로와 파일명 규칙을 바꾸지 않는다.**

- 종목 로그 `wiki/news/tickers/{TICKER} - {COMPANY}.md`, 시장 노드 종합 `wiki/news/markets/{map_id}/{market_id}.md`,
  날짜별 시그널 `wiki/news/signals/YYYY-MM-DD.md` (하루 한 파일).
- 모든 항목은 `type: claim`, `confidence: low`, `tags: [routine-news, ...]`. 글쓰기 형식은 [wiki/news/FORMAT.md](wiki/news/FORMAT.md),
  세부 규칙은 [wiki/news/README.md](wiki/news/README.md)와 [wiki/news/markets/README.md](wiki/news/markets/README.md).
- 루틴 산출물을 `wiki/news/` 밖(최상위 `news/`, 루트 노트, `wiki/notes/` 등)에 만들지 않는다.
- `_dashboard.md`는 본문 없는 색인이다. 날짜별 내용을 덧붙이지 않는다.
- 뉴스는 이 위키의 지식이 아니다. 뉴스를 보고 Luke에게 생각이 생기면 그때 `wiki/notes/`에 노트를 만들고 `source`에 뉴스 링크를 단다.
