"""
Step 2: Input contract resolution.
Determines source-of-truth input and field mappings based on priority:
  saas_words.jsonl > saas_words_review.xlsx > saas_words_review.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


# Canonical field sets per input type
_JSONL_FIELDS = [
    "word", "normalized_word", "decision", "candidate_modes",
    "confidence", "risk_flags", "source_file", "source_line", "pipeline_version",
]
_XLSX_FIELDS = [
    "word", "normalized_word", "decision", "primary_label",
    "candidate_modes", "confidence", "consensus_support", "consensus_oppose",
    "consensus_abstain", "why_accept", "risk_flags", "review_priority",
    "source_file", "source_line", "pipeline_version", "manual_note", "manual_override",
]
_CSV_FIELDS = [
    "word", "normalized_word", "decision", "candidate_modes",
    "confidence", "risk_flags",
]


def resolve_input_contract(discovered):
    """
    Given discovered file map, return a contract dict describing:
      - source_of_truth: 'jsonl' | 'xlsx' | 'csv' | None
      - source_file: absolute path
      - input_type: same as source_of_truth
      - fields_available: list of expected field names
      - auxiliary_files: list of (type, path) for non-primary inputs
      - warnings: list of warning strings
      - run_summary_file: path if present
    """
    contract = {
        "source_of_truth": None,
        "source_file": None,
        "input_type": None,
        "fields_available": [],
        "auxiliary_files": [],
        "warnings": [],
        "run_summary_file": discovered.get("run_summary"),
    }

    if discovered.get("jsonl"):
        contract["source_of_truth"] = "jsonl"
        contract["source_file"] = discovered["jsonl"]
        contract["input_type"] = "jsonl"
        contract["fields_available"] = list(_JSONL_FIELDS)
        for key in ("xlsx", "csv"):
            if discovered.get(key):
                contract["auxiliary_files"].append((key, discovered[key]))

    elif discovered.get("xlsx"):
        contract["source_of_truth"] = "xlsx"
        contract["source_file"] = discovered["xlsx"]
        contract["input_type"] = "xlsx"
        contract["fields_available"] = list(_XLSX_FIELDS)
        if discovered.get("csv"):
            contract["auxiliary_files"].append(("csv", discovered["csv"]))
        contract["warnings"].append("jsonl_not_found_using_xlsx")

    elif discovered.get("csv"):
        contract["source_of_truth"] = "csv"
        contract["source_file"] = discovered["csv"]
        contract["input_type"] = "csv"
        contract["fields_available"] = list(_CSV_FIELDS)
        contract["warnings"].append("jsonl_and_xlsx_not_found_using_csv")

    else:
        contract["warnings"].append("no_input_files_found")

    return contract
