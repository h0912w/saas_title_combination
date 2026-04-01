#!/usr/bin/env python3
"""
SaaS Title Combination Pipeline — main entry point.

Orchestrates all deterministic processing steps:
  1  Input discovery
  2  Input contract resolution
  3  Word loading
  4  Word preparation (normalization / dedup)
  5  2/3/4-word base combination generation
  6  Connector token expansion
  7  Combination deduplication & structuring
  8  [AI review placeholder — performed by Claude Code agents]
  9  Intermediate file writing
  10 Human-readable CSV/XLSX export

Usage:
  python src/pipeline.py
"""
import json
import logging
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import OUTPUT_INTERMEDIATE_DIR, OUTPUT_FINAL_DIR, OUTPUT_QA_DIR, PIPELINE_VERSION
from input_discovery import discover_inputs
from input_contract_resolver import resolve_input_contract
from word_loader import load_words
from word_preparer import prepare_words
from combination_generator import generate_combinations
from connector_expander import expand_with_connectors
from combination_normalizer import normalize_combinations
from intermediate_writer import write_intermediate
from human_exporter import export_human_readable
from utils import write_json, write_jsonl, ensure_dir

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def _write_qa_placeholders():
    """Create empty QA output files as targets for AI review agents."""
    ensure_dir(OUTPUT_QA_DIR)
    write_json(
        os.path.join(OUTPUT_QA_DIR, "qa_report.json"),
        {
            "pipeline_version": PIPELINE_VERSION,
            "status": "pending_ai_review",
            "note": (
                "Populate this file by running the qa-chief-council agent "
                "via the main-orchestrator."
            ),
            "total_reviewed": 0,
            "findings_count": 0,
            "disagreements_count": 0,
            "approval_status": "pending",
        },
    )
    write_jsonl(os.path.join(OUTPUT_QA_DIR, "qa_findings.jsonl"), [])
    write_jsonl(os.path.join(OUTPUT_QA_DIR, "qa_disagreements.jsonl"), [])


def run_pipeline():
    start_time = datetime.utcnow().isoformat() + "Z"
    log.info("=" * 60)
    log.info("SaaS Title Combination Pipeline  version=%s", PIPELINE_VERSION)
    log.info("=" * 60)

    ensure_dir(OUTPUT_INTERMEDIATE_DIR)
    ensure_dir(OUTPUT_FINAL_DIR)
    ensure_dir(OUTPUT_QA_DIR)

    # ------------------------------------------------------------------
    # Step 1: Input discovery
    # ------------------------------------------------------------------
    log.info("Step 1/10  Discovering input files …")
    discovered, found_files = discover_inputs()
    if not found_files:
        log.error("No input files found in /input/.  Aborting.")
        sys.exit(1)
    log.info("  Found: %s", [f[0] for f in found_files])

    # ------------------------------------------------------------------
    # Step 2: Input contract resolution
    # ------------------------------------------------------------------
    log.info("Step 2/10  Resolving input contract …")
    contract = resolve_input_contract(discovered)
    if not contract["source_of_truth"]:
        log.error("Could not resolve input contract.  Aborting.")
        sys.exit(1)
    log.info("  Source of truth : %s", contract["source_of_truth"])
    log.info("  File            : %s", contract["source_file"])
    if contract["warnings"]:
        log.warning("  Warnings: %s", contract["warnings"])

    # ------------------------------------------------------------------
    # Step 3: Load accepted words
    # ------------------------------------------------------------------
    log.info("Step 3/10  Loading accepted words …")
    raw_words, skipped_words = load_words(contract)
    log.info("  Loaded=%d  Skipped=%d", len(raw_words), len(skipped_words))
    if not raw_words:
        log.error("No accepted words loaded.  Aborting.")
        sys.exit(1)

    # ------------------------------------------------------------------
    # Step 4: Normalize & deduplicate words
    # ------------------------------------------------------------------
    log.info("Step 4/10  Preparing words …")
    prepared_words, duplicate_words = prepare_words(raw_words)
    log.info("  Prepared=%d  Duplicates removed=%d", len(prepared_words), len(duplicate_words))

    # ------------------------------------------------------------------
    # Step 5: Generate base combinations
    # ------------------------------------------------------------------
    log.info("Step 5/10  Generating 2/3/4-word base combinations …")
    base_combos, word_meta = generate_combinations(prepared_words)
    log.info(
        "  2-word=%d  3-word=%d  4-word=%d",
        len(base_combos["2word"]),
        len(base_combos["3word"]),
        len(base_combos["4word"]),
    )

    # ------------------------------------------------------------------
    # Step 6: Expand with connector tokens
    # ------------------------------------------------------------------
    log.info("Step 6/10  Expanding with connector tokens …")
    expanded = expand_with_connectors(base_combos)
    log.info("  Total expanded variants: %d", len(expanded))

    # ------------------------------------------------------------------
    # Step 7: Normalize & deduplicate combinations
    # ------------------------------------------------------------------
    log.info("Step 7/10  Deduplicating and structuring combinations …")
    accepted_combinations, rejected_combinations = normalize_combinations(expanded, word_meta)
    log.info(
        "  Accepted=%d  Rejected(dup)=%d",
        len(accepted_combinations),
        len(rejected_combinations),
    )

    # ------------------------------------------------------------------
    # Step 8: AI quality review (performed by Claude Code agents)
    # ------------------------------------------------------------------
    log.info("Step 8/10  [AI review] Placeholder — run main-orchestrator agent for full AI review.")
    disagreements = []  # Populated by multi-agent review councils

    # ------------------------------------------------------------------
    # Step 9: Write intermediate files
    # ------------------------------------------------------------------
    log.info("Step 9/10  Writing intermediate files …")
    intermediate_paths = write_intermediate(
        combinations=accepted_combinations,
        rejected=rejected_combinations,
        disagreements=disagreements,
        contract=contract,
        words=prepared_words,
        skipped_words=skipped_words,
        duplicates=duplicate_words,
    )
    for name, path in intermediate_paths.items():
        log.info("  [OK] %s", path)

    # ------------------------------------------------------------------
    # Step 10: Export CSV / XLSX (reads from intermediate — 2-stage rule)
    # ------------------------------------------------------------------
    log.info("Step 10/10  Exporting human-readable output …")
    export_paths = export_human_readable(start_time=start_time, contract=contract)
    log.info("  CSV  : %s  (%d rows)", export_paths["csv_path"], export_paths["combination_count"])
    log.info("  XLSX : %s", export_paths["xlsx_path"])
    log.info("  Run summary: %s", export_paths["run_summary_path"])

    # ------------------------------------------------------------------
    # QA placeholder files
    # ------------------------------------------------------------------
    _write_qa_placeholders()

    log.info("=" * 60)
    log.info("Pipeline complete.  Total combinations: %d", len(accepted_combinations))
    log.info("=" * 60)

    return {
        "status": "success",
        "pipeline_version": PIPELINE_VERSION,
        "total_combinations": len(accepted_combinations),
        "intermediate": intermediate_paths,
        "final": export_paths,
        "qa_dir": OUTPUT_QA_DIR,
    }


if __name__ == "__main__":
    result = run_pipeline()
    print(json.dumps(result, indent=2, ensure_ascii=False))
