---
title: "Universal Transformers (Dehghani et al., 2018)"
captured: 2026-12-01
consumed:
kind: paper
source: https://arxiv.org/abs/1807.03819
raw:             # PDF 저장 전
people: ["[[Mostafa Dehghani]]", "[[Stephan Gouws]]", "[[Oriol Vinyals]]", "[[Jakob Uszkoreit]]", "[[Łukasz Kaiser]]"]
orgs: ["[[Google Brain]]", "[[DeepMind]]"]
concepts: ["[[Loop Transformer]]", "[[Adaptive Computation Time]]"]
---

# Universal Transformers (Dehghani et al., 2018)

## 한 줄 요약
층마다 다른 파라미터를 쓰는 대신, 하나의 트랜스포머 블록을 깊이 방향으로 반복 적용하는 구조를 제안한 논문 (ICLR 2019).

## 핵심 내용

> [!warning] 예시 노트 — 원본 미첨부
> `raw/`에 PDF가 없어 Claude가 기억으로 쓴 개요입니다. PDF를 넣고 다시 ingest하면 원본 근거로 고쳐 씁니다.

- **가중치 공유 반복**: 같은 변환 블록을 모든 위치에 대해 여러 번 반복 적용한다. 깊이가 "층 수"가 아니라 "반복 횟수"가 된다. RNN이 시간 방향으로 반복하듯 깊이 방향으로 반복하는 셈.
- **위치별 동적 정지**: Adaptive Computation Time(ACT)을 써서 토큰마다 반복을 언제 멈출지 따로 정한다. 어려운 토큰에 더 많은 계산을 쓴다.
- **주장**: 일정 가정 아래 튜링 완전하며, 알고리즘형 과제와 일부 언어 과제에서 표준 트랜스포머보다 낫다고 보고.

## 내 생각
<!-- Luke만 작성. -->

### 2026-12-01
- (Luke 작성 대기)

## 연결
- 개념 페이지 생성: [[Loop Transformer]] (이 논문이 제안한 구조), 부모 [[AI 아키텍처]]
- 링크만: [[Adaptive Computation Time]], 저자 5명 — 아직 노트 1개에서만 언급
