# Luke Wiki

내가 본 것(유튜브·팟캐스트·논문·기사)과 그에 대한 **내 생각**을 날짜와 함께 쌓고,
그 위에 LLM이 인물·조직 그래프와 개념 계층을 정리하는 개인 위키. 규칙은 [CLAUDE.md](CLAUDE.md).

| 위치 | 용도 | 누가 쓰나 |
|---|---|---|
| `raw/` | 원본 보관 (수정 금지) | 나 / LLM |
| `wiki/notes/` | 원본 1개 = 노트 1개. 요약 + **내 생각** | 요약은 LLM, 내 생각은 나만 |
| `wiki/entities/` | 사람·조직·모델 — 관계와 주장(시간순) | LLM |
| `wiki/concepts/` | 개념과 범주 — `parent`로 계층 연결 | LLM |
| `wiki/index.md` · `log.md` | 목록 · 작업 이력 | LLM |
| `_templates/` | 노트·인물·개념 템플릿 | |
| `wiki/news/` | 뉴스 루틴 자동 수집 (대시보드용, 이 위키의 지식 아님) | 루틴 |
| `archive/` | 2026-12-01 이전 위키 (읽기 전용) | |

## 쓰는 법

1. 원본을 `raw/`에 넣는다 (없으면 URL만).
2. `_templates/note.md`로 노트를 만들고 `## 내 생각`에 한 줄이라도 쓴다.
3. LLM에게 ingest를 맡기면 요약을 채우고 인물·개념 페이지를 연결한다.

## 구조 검증

```bash
python scripts/validate_vault.py
```
