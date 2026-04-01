"""
Step 10: Human-readable final output generation.
Reads intermediate title_combinations.jsonl and produces:
  output/final/title_combinations.csv
  output/final/title_combinations_review.xlsx
  output/final/run_summary.json

Must read from intermediate files — never skip the intermediate stage.
"""
import csv
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import read_jsonl, write_json, ensure_dir
from config import OUTPUT_INTERMEDIATE_DIR, OUTPUT_FINAL_DIR, PIPELINE_VERSION


# Canonical CSV column order — do not change without explicit requirement
CSV_COLUMNS = [
    "combination_id",
    "surface_form",
    "normalized_surface_form",
    "token_count",
    "pattern_type",
    "base_words",
    "connector_tokens",
    "generation_path",
    "validation_support",
    "validation_oppose",
    "validation_abstain",
    "risk_flags",
    "pipeline_version",
]


def _row_dict(c):
    """Convert a combination record to a flat CSV row dict."""
    validation = c.get("validation", {})
    return {
        "combination_id": c.get("combination_id", ""),
        "surface_form": c.get("surface_form", ""),
        "normalized_surface_form": c.get("normalized_surface_form", ""),
        "token_count": c.get("token_count", ""),
        "pattern_type": c.get("pattern_type", ""),
        "base_words": json.dumps(c.get("base_words", []), ensure_ascii=False),
        "connector_tokens": json.dumps(c.get("connector_tokens", []), ensure_ascii=False),
        "generation_path": c.get("generation_path", ""),
        "validation_support": validation.get("support", 0),
        "validation_oppose": validation.get("oppose", 0),
        "validation_abstain": validation.get("abstain", 0),
        "risk_flags": json.dumps(c.get("risk_flags", []), ensure_ascii=False),
        "pipeline_version": c.get("pipeline_version", ""),
    }


def _export_csv(combinations, path):
    ensure_dir(os.path.dirname(path))
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for c in combinations:
            writer.writerow(_row_dict(c))


def _export_xlsx(combinations, path):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        raise ImportError("openpyxl is required. Run: pip install openpyxl")

    ensure_dir(os.path.dirname(path))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "title_combinations"

    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for col_idx, col_name in enumerate(CSV_COLUMNS, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for row_idx, c in enumerate(combinations, 2):
        row = _row_dict(c)
        for col_idx, col_name in enumerate(CSV_COLUMNS, 1):
            ws.cell(row=row_idx, column=col_idx, value=row[col_name])

    # Auto-size columns (capped at 60)
    for col in ws.columns:
        max_len = max(
            (len(str(cell.value)) if cell.value is not None else 0) for cell in col
        )
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)

    wb.save(path)


def _write_run_summary(combinations, contract, start_time, path):
    ensure_dir(os.path.dirname(path))
    write_json(path, {
        "pipeline_version": PIPELINE_VERSION,
        "run_started_at": start_time,
        "run_completed_at": datetime.utcnow().isoformat() + "Z",
        "input_source": contract.get("source_of_truth"),
        "input_file": os.path.basename(contract.get("source_file") or ""),
        "total_combinations": len(combinations),
        "output_files": {
            "intermediate_jsonl": "output/intermediate/title_combinations.jsonl",
            "intermediate_summary": "output/intermediate/title_combinations_summary.json",
            "final_csv": "output/final/title_combinations.csv",
            "final_xlsx": "output/final/title_combinations_review.xlsx",
        },
        "status": "completed",
    })


def export_human_readable(start_time, contract):
    """
    Read intermediate JSONL and produce CSV, XLSX, and run summary.
    This function enforces the 2-stage output rule.

    Returns:
        dict with paths and combination count
    """
    intermediate_path = os.path.join(OUTPUT_INTERMEDIATE_DIR, "title_combinations.jsonl")
    if not os.path.isfile(intermediate_path):
        raise FileNotFoundError(
            f"Intermediate file not found: {intermediate_path}\n"
            "Human export requires the intermediate stage to complete first."
        )

    combinations = read_jsonl(intermediate_path)
    ensure_dir(OUTPUT_FINAL_DIR)

    csv_path = os.path.join(OUTPUT_FINAL_DIR, "title_combinations.csv")
    xlsx_path = os.path.join(OUTPUT_FINAL_DIR, "title_combinations_review.xlsx")
    summary_path = os.path.join(OUTPUT_FINAL_DIR, "run_summary.json")

    _export_csv(combinations, csv_path)
    _export_xlsx(combinations, xlsx_path)
    _write_run_summary(combinations, contract, start_time, summary_path)

    return {
        "csv_path": csv_path,
        "xlsx_path": xlsx_path,
        "run_summary_path": summary_path,
        "combination_count": len(combinations),
    }
