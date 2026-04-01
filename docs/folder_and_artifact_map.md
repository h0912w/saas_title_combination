# 폴더 구조 및 산출물 맵

## 1. 목표 폴더 구조
```text
/project-root
 ├── CLAUDE.md
 ├── /.claude
 │   ├── /skills
 │   │   ├── /input-discovery
 │   │   ├── /input-contract-resolver
 │   │   ├── /upstream-word-loader
 │   │   ├── /word-preparer
 │   │   ├── /combination-generator
 │   │   ├── /connector-expander
 │   │   ├── /combination-normalizer
 │   │   ├── /combination-review-runner
 │   │   ├── /consensus-engine
 │   │   ├── /intermediate-writer
 │   │   ├── /human-exporter
 │   │   └── /qa-report-collator
 │   └── /agents
 │       ├── /main-orchestrator
 │       ├── /input-contract-council
 │       ├── /word-load-council
 │       ├── /preparation-council
 │       ├── /generation-council
 │       ├── /connector-council
 │       ├── /combination-review-council
 │       ├── /output-review-council
 │       └── /qa-chief-council
 ├── /input
 ├── /output
 │   ├── /intermediate
 │   ├── /final
 │   └── /qa
 └── /docs
```

## 2. 이 문서 세트에서 직접 제공하는 범위
- `CLAUDE.md`
- `docs/` 아래 참조 문서들

## 3. Claude Code가 프로젝트 생성 과정에서 만들 항목
- `/.claude/skills/*`
- `/.claude/agents/*`

위 항목들은 자동 생성 대상이므로, 본 문서 세트는 해당 항목의 **역할/명세**를 제공하고 실제 생성은 Claude Code가 수행하도록 한다.

## 4. 주요 스킬/스크립트와 역할
| 스킬/스크립트 | 역할 | 트리거 조건 |
|---|---|---|
| `input-discovery` | `/input/` 파일 탐색 | 실행 시작 시 |
| `input-contract-resolver` | JSONL/XLSX/CSV 계약 해석 | 입력 파일 탐지 후 |
| `upstream-word-loader` | 업스트림 채택 단어 로드 | 입력 계약 확정 후 |
| `word-preparer` | 정규화, 중복 제거, 준비 | 단어 로드 후 |
| `combination-generator` | 2/3/4단어 조합 생성 | 기본 단어 집합 준비 후 |
| `connector-expander` | 전치사/기능어 포함 변형 생성 | 원시 조합 생성 후 |
| `combination-normalizer` | 구조화/중복 제거 | 연결 토큰 적용 후 |
| `combination-review-runner` | 다중 에이전트 검토 호출 | 구조화 후 |
| `consensus-engine` | 합의 계산 | 검토 결과 수집 후 |
| `intermediate-writer` | JSONL/JSON 저장 | 합의 완료 후 |
| `human-exporter` | CSV/XLSX 생성 | 중간 산출물 저장 후 |
| `qa-report-collator` | QA 보고서 집계 | QA 검토 후 |

## 5. 에이전트 카운슬 구조
- `main-orchestrator`: 전체 파이프라인 조율, 단계 호출, 실패 처리, QA 재실행 트리거
- `input-contract-council`: 업스트림 산출물 구조 판정
- `word-load-council`: 채택 단어 레코드 적재 검토
- `preparation-council`: 단어 준비/중복 제거 검토
- `generation-council`: 조합 생성 커버리지 검토
- `connector-council`: 연결 토큰 규칙 검토
- `combination-review-council`: 조합 품질/형태 검토
- `output-review-council`: 중간 산출물/최종 CSV 구조 검토
- `qa-chief-council`: QA 실행 및 최종 승인/반려

## 6. 데이터 전달 원칙
- 대용량 레코드는 `/output/intermediate/*.jsonl` 기준으로 파일 전달한다.
- 최종 사용자용 결과는 `/output/final/*.csv`, `/output/final/*.xlsx`에 둔다.
- QA 로그는 `/output/qa/*.json`, `/output/qa/*.jsonl`에 둔다.
- 에이전트 간에는 가능하면 파일 경로만 전달하고 대용량 본문을 인라인으로 넘기지 않는다.
