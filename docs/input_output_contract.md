# 입력/출력 계약 상세

## 1. 입력 계약

### 1.1 입력 기본 경로
- 기본 입력 경로는 `/input/` 이다.
- 본 프로젝트는 업스트림 단어 추출 프로젝트의 산출물 구조를 직접 입력 계약으로 채택한다.

### 1.2 지원 입력 파일
1. `/input/saas_words.jsonl`
   - 최우선 표준 입력
   - 최종 채택 단어 목록의 주 출력 파일
2. `/input/saas_words_review.xlsx`
   - 사람 검토용 엑셀 입력
   - `accepted_words` 시트 우선
3. `/input/saas_words_review.csv`
   - 평면 테이블 입력
4. `/input/run_summary.json`
   - 보조 메타데이터 입력
   - 직접 조합 생성 필수 입력은 아니지만 버전/정책 기록 비교용으로 사용 가능

### 1.3 입력 우선순위
- `saas_words.jsonl`
- `saas_words_review.xlsx`
- `saas_words_review.csv`

동일 실행에서 여러 파일이 동시에 존재하면 가장 구조가 풍부한 입력을 우선 사용한다. JSONL이 있으면 JSONL을 source of truth로 사용하고, XLSX/CSV는 보조 검증용으로 사용한다.

### 1.4 JSONL 기준 스키마
```json
{"word":"merge","normalized_word":"merge","decision":"accept","candidate_modes":["functional","brandable"],"confidence":0.82,"consensus":{"support":8,"oppose":1,"abstain":1},"why_accept":["usable_in_tool_title","clear_english","high_reuse_potential"],"risk_flags":[],"source_file":"all_words_deduped.txt.zst","source_line":12345,"pipeline_version":"v2"}
```

### 1.5 필수 입력 필드
- `word` 또는 `normalized_word`
- `decision` (존재 시 `accept`만 조합 대상으로 사용)

### 1.6 권장 입력 필드
- `candidate_modes`
- `confidence`
- `risk_flags`
- `source_file`
- `source_line`
- `pipeline_version`

### 1.7 XLSX 입력 시 기대 컬럼
- `word`
- `normalized_word`
- `decision`
- `primary_label`
- `candidate_modes`
- `confidence`
- `consensus_support`
- `consensus_oppose`
- `consensus_abstain`
- `why_accept`
- `risk_flags`
- `review_priority`
- `source_file`
- `source_line`
- `pipeline_version`
- `manual_note`
- `manual_override`

우선 사용 컬럼은 `word`, `normalized_word`, `decision`, `candidate_modes`, `confidence`, `risk_flags` 이다.

## 2. 출력 계약

### 2.1 2단계 출력 구조

#### 1차 출력: AI 친화 중간 산출물
- `/output/intermediate/title_combinations.jsonl`
- `/output/intermediate/title_combinations_summary.json`
- `/output/intermediate/disagreement_log.jsonl`
- `/output/intermediate/rejected_combination_candidates.jsonl`
- `/output/intermediate/input_contract_report.json`

#### 2차 출력: 사람이 보기 쉬운 최종 파일
- `/output/final/title_combinations.csv`
- `/output/final/title_combinations_review.xlsx`
- `/output/final/run_summary.json`
- `/output/qa/qa_report.json`
- `/output/qa/qa_findings.jsonl`
- `/output/qa/qa_disagreements.jsonl`

### 2.2 `title_combinations.jsonl` 권장 스키마
```json
{
  "combination_id":"cmb_00000001",
  "token_count":3,
  "tokens":["merge","for","pdf"],
  "surface_form":"Merge for PDF",
  "normalized_surface_form":"merge for pdf",
  "base_words":["merge","pdf"],
  "connector_tokens":["for"],
  "pattern_type":"word+prep+word",
  "source_words":[
    {"word":"merge","normalized_word":"merge","candidate_modes":["functional","brandable"]},
    {"word":"pdf","normalized_word":"pdf","candidate_modes":["functional"]}
  ],
  "generation_path":"2word_with_connector",
  "validation":{"support":4,"oppose":1,"abstain":0},
  "risk_flags":[],
  "pipeline_version":"v1"
}
```

### 2.3 `title_combinations.csv` 권장 컬럼
- `combination_id`
- `surface_form`
- `normalized_surface_form`
- `token_count`
- `pattern_type`
- `base_words`
- `connector_tokens`
- `generation_path`
- `validation_support`
- `validation_oppose`
- `validation_abstain`
- `risk_flags`
- `pipeline_version`

## 3. 계약 유지 규칙
- 출력 컬럼명과 열 순서는 명시 요구 없이는 변경하지 않는다.
- JSONL은 후속 AI 재입력을 우선 고려한 구조화 형식을 유지한다.
- CSV/XLSX는 중간 산출물을 다시 읽어서 생성해야 하며, 중간 단계 생략을 허용하지 않는다.
- 사람이 보기 쉬운 파일을 위해 구조를 단순화하더라도 JSONL 원본 메타데이터 보존 전략은 유지한다.
