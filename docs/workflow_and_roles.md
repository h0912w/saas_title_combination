# 워크플로우 및 역할 분리 상세

## 1. 전체 흐름
1. 입력 파일 탐색
2. 업스트림 입력 계약 식별
3. 채택 단어 레코드 적재
4. 조합 생성용 단어 정규화 및 준비
5. 2/3/4단어 조합 생성
6. 연결 토큰 삽입 규칙 적용
7. 중복 제거 및 구조화 저장
8. 다중 에이전트 검토 및 합의
9. AI 친화 중간 산출물 저장
10. 중간 산출물을 다시 입력으로 받아 CSV/XLSX 생성
11. QA 에이전트가 실제 사용자 파이프라인 재실행
12. QA 다중 에이전트 최종 검수
13. 결함 시 코딩 에이전트 피드백 → 수정 → 전체 QA 재실행

## 2. 단계별 상세 정의

### 단계 1. 입력 파일 탐색
- 목적: `/input/`에서 업스트림 산출물 구조에 맞는 입력 파일을 찾는다.
- 출력: 후보 파일 목록
- 코드 처리: `input-discovery`
- AI 판단: `input-contract-checker-a`, `input-contract-checker-b`, `input-contract-checker-c`, `input-contract-consensus`
- 성공 기준: `saas_words.jsonl`, `saas_words_review.xlsx`, `saas_words_review.csv` 중 하나 이상 탐지
- 실패 시: 자동 재시도 1회 후 에스컬레이션

### 단계 2. 업스트림 입력 계약 식별
- 목적: 소스 오브 트루스 입력 형식 결정
- 출력: 선택된 입력 타입(JSONL/XLSX/CSV), 사용 시트/컬럼/필드 정보
- 코드 처리: `input-contract-resolver`
- AI 판단: `contract-auditor-a`, `contract-auditor-b`, `contract-auditor-c`, `contract-consensus-chief`
- 성공 기준: 우선순위 기반 source of truth와 필수 필드 매핑 확정

### 단계 3. 채택 단어 레코드 적재
- 목적: 조합 생성 대상 단어를 추출
- 규칙:
  - JSONL이면 `decision=accept`만 채택
  - XLSX면 `accepted_words` 시트 우선
  - `manual_override`가 있으면 우선 적용 가능
- 코드 처리: `upstream-word-loader`
- AI 판단: `word-load-auditor-a`, `word-load-auditor-b`, `word-load-auditor-c`, `word-load-consensus`

### 단계 4. 조합 생성용 단어 준비
- 목적: 정규화, 중복 제거, 위험 플래그 계승
- 출력: 조합 생성용 기본 단어 집합
- 코드 처리: `word-preparer`
- AI 판단: `prep-auditor-recall`, `prep-auditor-noise`, `prep-auditor-edgecase`, `prep-consensus`

### 단계 5. 2/3/4단어 조합 생성
- 목적: 길이별 조합 후보 생성
- 규칙:
  - 2개, 3개, 4개 단어 조합 생성
  - 연결 토큰 없는 순수 조합 허용
- 코드 처리: `combination-generator`
- AI 판단: `combination-coverage-a`, `combination-coverage-b`, `combination-coverage-c`, `combination-coverage-consensus`

### 단계 6. 연결 토큰 삽입 규칙 적용
- 목적: 자연스러운 제목 형태 변형 생성
- 예시:
  - `merge pdf` → `merge for pdf`
  - `convert image text` → `convert image to text`
  - `notes team sync` → `notes for team sync`
- 코드 처리: `connector-expander`
- AI 판단: `connector-judge-01`, `connector-judge-02`, `connector-judge-03`, `connector-consensus-chief`

### 단계 7. 중복 제거 및 구조화
- 목적: 중복 표면형 제거 및 JSONL 직렬화 가능 구조화
- 코드 처리: `combination-normalizer`
- AI 판단: `dedupe-auditor-a`, `dedupe-auditor-b`, `dedupe-auditor-c`, `dedupe-consensus`

### 단계 8. 다중 에이전트 품질 검토 및 합의
- 목적: 제목 형태 이상 여부와 구조 오류 검토
- 코드 처리: `combination-review-runner`, `consensus-engine`
- AI 판단:
  - `title-shape-reviewer-01`
  - `title-shape-reviewer-02`
  - `title-shape-reviewer-03`
  - `title-shape-challenger-01`
  - `title-shape-challenger-02`
  - `title-shape-consensus-chief`
- 산출: 승인/보완/제외 태그, risk flag, 검토 수치

### 단계 9. AI 친화 중간 산출물 저장
- 코드 처리: `intermediate-writer`
- AI 판단: `machine-output-auditor-a`, `machine-output-auditor-b`, `machine-output-auditor-c`, `machine-output-consensus`
- 필수: JSONL/JSON 파싱 가능, 필수 필드 누락 금지

### 단계 10. CSV/XLSX 생성
- 목적: 중간 산출물을 다시 읽어 사람이 보기 쉬운 파일 생성
- 코드 처리: `human-exporter`
- AI 판단: `human-output-auditor-a`, `human-output-auditor-b`, `human-output-auditor-c`, `human-output-consensus`

### 단계 11. QA 에이전트 실사용 파이프라인 재현
- 목적: 실제 사용자 엔트리포인트 그대로 재실행
- 코드 처리: 없음. 실사용 엔트리포인트 직접 사용
- AI 판단: `qa-runtime-operator`, `qa-runtime-observer-a`, `qa-runtime-observer-b`, `qa-runtime-chief`

### 단계 12. QA 결과물 다중 에이전트 최종 검수
- 코드 처리: `qa-report-collator`
- AI 판단:
  - `qa-input-contract-auditor`
  - `qa-generation-auditor`
  - `qa-machine-output-auditor`
  - `qa-human-output-auditor`
  - `qa-coverage-auditor`
  - `qa-chief-reviewer`

## 3. 판단과 코드의 역할 분리

| 업무 | 담당 주체 | 처리 방식 |
|---|---|---|
| 업스트림 입력 구조 판정 | `input-contract-checker-*`, `contract-consensus-chief` | AI 판단 |
| 파일 탐색 및 로드 | `input-discovery`, `input-contract-resolver`, `upstream-word-loader` | 스크립트 |
| JSONL/XLSX/CSV 필드 매핑 | `input-contract-resolver` + 계약 감사 에이전트 | 스크립트 + AI 검토 |
| 단어 준비/정규화/중복 제거 | `word-preparer` | 스크립트 |
| 조합 생성 | `combination-generator` | 스크립트 |
| 연결 토큰 삽입 | `connector-expander` | 스크립트 중심 + AI 검토 |
| 조합 구조/자연스러움 검토 | `title-shape-reviewer-*`, `title-shape-challenger-*`, `title-shape-consensus-chief` | AI 판단 |
| AI 친화 중간 산출물 저장 | `intermediate-writer` | 스크립트 |
| CSV/XLSX 생성 | `human-exporter` | 스크립트 |
| 출력 무결성 검토 | `machine-output-auditor-*`, `human-output-auditor-*` | AI 판단 |
| 실제 사용자 파이프라인 재실행 | `qa-runtime-operator` | 실사용 파이프라인 직접 수행 |
| QA 최종 검수 | `qa-*-auditor`, `qa-chief-reviewer` | AI 판단 |

## 4. 다중 더블체크 원칙
- 모든 주요 판단 단계는 주판정 → 반대검토 → 재반박/보완 → 합의 에이전트 승인 → 불일치 로그 저장 순서를 따른다.
- 중요 판단 단계는 최소 3명, 핵심 품질 판단은 5명 이상 사용한다.
- 입력 계약 충돌 시 더 구조가 풍부한 입력을 우선한다.
- 품질 판단 충돌 시 즉시 폐기보다 `risk_flags` 부착 후 보존 가능성을 먼저 검토한다.
- QA 반려 시 부분 패치로 끝내지 않고 전체 QA를 다시 수행한다.
