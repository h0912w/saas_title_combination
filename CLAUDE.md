# CLAUDE.md

## 최상위 절대 규칙
- 원본 설계서 정보 누락 0%를 유지한다. `CLAUDE.md`에 다 못 담는 내용은 반드시 `docs/`에 분리하고, 작업 전후로 `docs/coverage_checklist.md` 기준으로 누락 여부를 다시 확인한다.
- `README`는 만들지 않는다. 안내성 내용도 필요한 경우 `docs/` 문서에 넣는다.
- 코드나 문서를 수정한 뒤에는 반드시 QA 에이전트가 **실제 사용자와 동일한 엔트리포인트와 파이프라인**으로 전체 검사를 수행해야 한다.
- QA 전용 별도 소프트웨어를 만들지 않는다. QA는 실제 입력을 넣고 실제 출력 파일을 생성해 검증한다.
- 설계서에 명시된 **LLM 처리 영역 vs 스크립트 처리 영역 분리**는 항상 유지하며, 이 항목은 본문에서 제거하지 않는다.

## 프로젝트 정의
- 입력: 업스트림 단어 추출 프로젝트 산출물(`/input/saas_words.jsonl`, `/input/saas_words_review.xlsx`, `/input/saas_words_review.csv`, 선택적으로 `/input/run_summary.json`).
- 처리: 채택 단어를 로드하고 정규화한 뒤 2·3·4단어 조합 및 연결 토큰 변형을 생성하고, 다중 에이전트 검토/합의를 거쳐 구조화 결과를 저장한다.
- 출력: 먼저 AI 친화 JSONL/JSON 중간 산출물을 만들고, 그 중간 산출물을 다시 읽어 CSV/XLSX 최종 산출물을 생성한다.

## 범위 / 비범위
- 포함: 입력 계약 해석, 채택 단어 적재, 정규화, 2/3/4단어 조합 생성, 연결 토큰 삽입, 중복 제거, 중간 산출물 저장, 최종 CSV/XLSX 생성, 불일치 로그 저장, 실사용 파이프라인 QA.
- 제외: 단일 단어 추출 자체, 검색량 조사, 경쟁도 조사, 도메인 가용성 조사, 최종 SaaS 사업성 평가, 실제 웹서비스 구현.

## 우선순위
1. 원본 설계서 누락 0%
2. 입력/출력 계약 준수
3. 기존 동작 안정성 및 재현성
4. QA 통과 가능성
5. 구조 명확성
6. 성능 및 미관 개선

## 입력 계약 고정 규칙
- 입력 기본 경로는 `/input/` 이다.
- 입력 우선순위는 `saas_words.jsonl` > `saas_words_review.xlsx` > `saas_words_review.csv` 이다.
- 여러 입력이 동시에 있으면 가장 구조가 풍부한 파일을 source of truth로 사용하고 나머지는 보조 검증용으로만 사용한다.
- JSONL에서는 `decision=accept` 레코드만 조합 대상으로 사용한다.
- 필수 필드는 `word` 또는 `normalized_word`이며, `decision` 필드가 있으면 반드시 반영한다.
- 권장 메타데이터(`candidate_modes`, `confidence`, `risk_flags`, `source_file`, `source_line`, `pipeline_version`)는 가능한 유지한다.
- XLSX 입력은 `accepted_words` 시트를 우선 사용한다.
- 입력 계약 세부 내용은 `docs/input_output_contract.md`를 따른다.

## 출력 계약 고정 규칙
- 출력은 반드시 2단계다.
  - 1차: `/output/intermediate/` 아래 AI 친화 JSONL/JSON
  - 2차: 1차 산출물을 다시 읽어 `/output/final/` 아래 CSV/XLSX 생성
- 필수 중간 산출물:
  - `/output/intermediate/title_combinations.jsonl`
  - `/output/intermediate/title_combinations_summary.json`
  - `/output/intermediate/disagreement_log.jsonl`
  - `/output/intermediate/rejected_combination_candidates.jsonl`
  - `/output/intermediate/input_contract_report.json`
- 필수 최종 산출물:
  - `/output/final/title_combinations.csv`
  - `/output/final/title_combinations_review.xlsx`
  - `/output/final/run_summary.json`
  - `/output/qa/qa_report.json`
  - `/output/qa/qa_findings.jsonl`
  - `/output/qa/qa_disagreements.jsonl`
- 출력 컬럼/스키마는 임의 변경하지 않는다. 세부 스키마는 `docs/input_output_contract.md`를 따른다.

## 워크플로우 고정 순서
1. `/input/` 탐색
2. 입력 계약 식별 및 source of truth 결정
3. 채택 단어 레코드 적재
4. 단어 정규화/중복 제거/메타데이터 준비
5. 2·3·4단어 원시 조합 생성
6. 연결 토큰 삽입 변형 생성
7. 중복 제거 및 구조화
8. 다중 에이전트 품질 검토 및 합의
9. 중간 산출물 저장
10. 중간 산출물을 다시 읽어 CSV/XLSX 생성
11. 동일 엔트리포인트로 QA 전체 재실행
12. QA 다중 에이전트 검수
13. 문제 발견 시 수정 후 전체 QA 재실행

## 판단과 코드의 역할 분리
- 스크립트 처리:
  - 파일 탐색 및 로드
  - JSONL/XLSX/CSV 파싱과 필드 매핑
  - 단어 정규화 및 중복 제거
  - 2/3/4단어 조합 생성
  - 연결 토큰 삽입 규칙 적용(기본 규칙)
  - 중간 JSONL/JSON 저장
  - 최종 CSV/XLSX 생성
- AI/LLM 처리:
  - 업스트림 입력 구조 판정 보조 및 계약 감사
  - 입력 해석 충돌 시 합의 판단
  - 연결 토큰 품질 검토
  - 제목 형태의 자연스러움/이상치 검토
  - 출력 무결성/리스크 플래그 검토
  - QA 최종 품질 판단
- 사용자 확인으로 남길 수 있는 영역:
  - 자동 확정 신뢰도가 낮은 해석 충돌
  - 정책상 제외/보존 경계 사례
- 세부 역할표는 `docs/workflow_and_roles.md`를 따른다.

## 수정 원칙
- 기존 구조를 유지하면서 필요한 파일만 최소 범위로 수정한다.
- 입출력 계약, 파일명, 시트명, 컬럼명, 폴더 구조는 명시 요구 없이는 바꾸지 않는다.
- 핵심 로직 교체 전에는 기존 정상 케이스와 예외 케이스를 모두 다시 검증한다.
- 미관용 리팩토링, 광범위한 구조 개편, 범위 밖 기능 추가는 후순위다.
- Agent/Skills 문서는 프로젝트 생성 과정에서 Claude Code가 만든다. 본 산출물은 `docs/` 기준의 수동 참조 문서를 제공한다.

## 금지사항
- `README` 생성 금지
- 출력 포맷 임의 변경 금지
- QA 전용 별도 소프트웨어 추가 금지
- 테스트/QA 없이 핵심 로직 교체 금지
- 예외를 숨기기 위한 무조건적 fallback 금지
- 설계서 범위를 넘어서는 검색량/경쟁도/도메인 평가 기능 추가 금지

## 핵심 예외/함정
- JSONL, XLSX, CSV 중 무엇이 truth인지 먼저 결정하지 않고 혼합 해석하지 않는다.
- `decision` 필드가 있을 때 accept 외 레코드를 조합 대상에 포함하지 않는다.
- XLSX는 반드시 `accepted_words` 시트 우선 원칙을 확인한다.
- 연결 토큰은 무제한 자유 생성이 아니라 허용 규칙 기반으로만 확장한다.
- 중간 산출물 없이 최종 CSV/XLSX를 바로 만들지 않는다.
- QA는 부분 테스트가 아니라 전체 파이프라인 재실행이어야 한다.

## 완료 기준
- `CLAUDE.md` + `docs/` 기준으로 원본 설계서 누락 0% 점검이 완료됨
- 입력 계약, 출력 계약, 워크플로우, 역할 분리, 실패 정책, QA 정책이 문서화됨
- QA가 실제 사용자 파이프라인을 통해 전체 기능을 검증함
- 치명적 결함이 없고 필수 산출물 경로/형식이 모두 유지됨
- 최종 확인은 `docs/coverage_checklist.md`를 기준으로 수행한다.

## 참조 문서
- `docs/input_output_contract.md`
- `docs/workflow_and_roles.md`
- `docs/validation_and_failure_policy.md`
- `docs/qa_policy.md`
- `docs/folder_and_artifact_map.md`
- `docs/coverage_checklist.md`
