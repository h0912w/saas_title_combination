"""
Step 9: Write AI-friendly intermediate output files.

Produces:
  output/intermediate/title_combinations.jsonl
  output/intermediate/title_combinations_summary.json
  output/intermediate/disagreement_log.jsonl
  output/intermediate/rejected_combination_candidates.jsonl
  output/intermediate/input_contract_report.json
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import write_jsonl, write_json, ensure_dir
from config import OUTPUT_INTERMEDIATE_DIR, PIPELINE_VERSION


def write_intermediate(combinations, rejected, disagreements, contract,
                       words, skipped_words, duplicates):
    """
    Write all intermediate files to OUTPUT_INTERMEDIATE_DIR.

    Returns:
        dict mapping logical name → absolute file path
    """
    ensure_dir(OUTPUT_INTERMEDIATE_DIR)

    # --- 1. title_combinations.jsonl ---
    comb_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "title_combinations.jsonl")
    write_jsonl(comb_path, combinations)

    # --- 2. title_combinations_summary.json ---
    by_path = {}
    by_token_count = {}
    for c in combinations:
        gp = c.get("generation_path", "unknown")
        by_path[gp] = by_path.get(gp, 0) + 1
        tc = str(c.get("token_count", "?"))
        by_token_count[tc] = by_token_count.get(tc, 0) + 1

    summary = {
        "pipeline_version": PIPELINE_VERSION,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "input_source": contract.get("source_of_truth"),
        "input_file": os.path.basename(contract.get("source_file") or ""),
        "word_count_accepted": len(words),
        "word_count_skipped": len(skipped_words),
        "word_count_duplicates": len(duplicates),
        "total_combinations": len(combinations),
        "rejected_duplicate_combinations": len(rejected),
        "by_generation_path": by_path,
        "by_token_count": by_token_count,
        "ai_review_status": "pending",
    }
    summary_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "title_combinations_summary.json")
    write_json(summary_path, summary)

    # --- 3. disagreement_log.jsonl ---
    disagree_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "disagreement_log.jsonl")
    write_jsonl(disagree_path, disagreements)

    # --- 4. rejected_combination_candidates.jsonl ---
    rejected_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "rejected_combination_candidates.jsonl")
    write_jsonl(rejected_path, rejected)

    # --- 5. input_contract_report.json ---
    contract_report = {
        "pipeline_version": PIPELINE_VERSION,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "resolved_source": contract.get("source_of_truth"),
        "source_file": contract.get("source_file"),
        "input_type": contract.get("input_type"),
        "fields_available": contract.get("fields_available", []),
        "auxiliary_files": contract.get("auxiliary_files", []),
        "warnings": contract.get("warnings", []),
        "run_summary_file": contract.get("run_summary_file"),
        "words_loaded": len(words),
        "words_skipped": len(skipped_words),
        "words_duplicates": len(duplicates),
        "skipped_sample": skipped_words[:20],
    }
    contract_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "input_contract_report.json")
    write_json(contract_path, contract_report)

    return {
        "combinations_jsonl": comb_path,
        "summary_json": summary_path,
        "disagreement_log_jsonl": disagree_path,
        "rejected_jsonl": rejected_path,
        "input_contract_report_json": contract_path,
    }
