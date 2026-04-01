"""
Step 3: Accepted word loading.
Loads accepted word records from the resolved source-of-truth input file.
Rules:
  - JSONL: decision=accept only
  - XLSX: accepted_words sheet preferred; manual_override overrides decision
  - CSV: decision=accept only; manual_override overrides decision
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import parse_list_field


def _word_record(word, raw):
    """Build a normalized word record from raw field values."""
    return {
        "word": word,
        "normalized_word": word.lower().strip(),
        "candidate_modes": parse_list_field(raw.get("candidate_modes")),
        "confidence": raw.get("confidence"),
        "risk_flags": parse_list_field(raw.get("risk_flags")),
        "source_file": str(raw.get("source_file") or ""),
        "source_line": raw.get("source_line"),
        "pipeline_version": str(raw.get("pipeline_version") or ""),
        "manual_override": raw.get("manual_override") or None,
    }


# ---------------------------------------------------------------------------
# JSONL loader
# ---------------------------------------------------------------------------

def _load_jsonl(filepath):
    accepted, skipped = [], []
    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                skipped.append({"line": line_num, "reason": f"json_parse_error: {e}"})
                continue

            word = (rec.get("normalized_word") or rec.get("word", "")).strip()
            if not word:
                skipped.append({"line": line_num, "reason": "no_word_field"})
                continue

            decision = rec.get("decision", "accept")
            if decision != "accept":
                skipped.append({"word": word, "reason": f"decision={decision}"})
                continue

            accepted.append(_word_record(word, rec))

    return accepted, skipped


# ---------------------------------------------------------------------------
# XLSX loader
# ---------------------------------------------------------------------------

def _load_xlsx(filepath):
    try:
        import openpyxl
    except ImportError:
        raise ImportError(
            "openpyxl is required for XLSX support. Run: pip install openpyxl"
        )

    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)

    # Prefer 'accepted_words' sheet
    sheet_name = "accepted_words" if "accepted_words" in wb.sheetnames else wb.sheetnames[0]
    ws = wb[sheet_name]
    rows = list(ws.rows)
    wb.close()

    if not rows:
        return [], [{"reason": "empty_sheet"}]

    headers = [str(cell.value).strip() if cell.value is not None else "" for cell in rows[0]]

    def col(name):
        try:
            return headers.index(name)
        except ValueError:
            return None

    idx = {
        "word": col("word"),
        "normalized_word": col("normalized_word"),
        "decision": col("decision"),
        "candidate_modes": col("candidate_modes"),
        "confidence": col("confidence"),
        "risk_flags": col("risk_flags"),
        "manual_override": col("manual_override"),
        "source_file": col("source_file"),
        "source_line": col("source_line"),
        "pipeline_version": col("pipeline_version"),
    }

    if idx["word"] is None and idx["normalized_word"] is None:
        raise ValueError(f"XLSX sheet '{sheet_name}' has no 'word' or 'normalized_word' column")

    accepted, skipped = [], []

    for row_num, row in enumerate(rows[1:], 2):
        vals = [cell.value for cell in row]

        def v(key):
            i = idx.get(key)
            return vals[i] if i is not None and i < len(vals) else None

        word_raw = v("normalized_word") or v("word")
        if not word_raw:
            continue
        word = str(word_raw).strip()
        if not word:
            continue

        manual_override = v("manual_override")
        decision_raw = v("decision")
        decision = str(decision_raw).strip() if decision_raw is not None else "accept"

        if manual_override:
            decision = "accept"

        if decision != "accept":
            skipped.append({"word": word, "row": row_num, "reason": f"decision={decision}"})
            continue

        raw = {k: v(k) for k in idx}
        accepted.append(_word_record(word, raw))

    return accepted, skipped


# ---------------------------------------------------------------------------
# CSV loader
# ---------------------------------------------------------------------------

def _load_csv(filepath):
    accepted, skipped = [], []

    with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return [], [{"reason": "empty_csv"}]

        for row_num, row in enumerate(reader, 2):
            word = (row.get("normalized_word", "") or row.get("word", "")).strip()
            if not word:
                skipped.append({"row": row_num, "reason": "no_word"})
                continue

            manual_override = row.get("manual_override", "").strip()
            decision = row.get("decision", "accept").strip()

            if manual_override:
                decision = "accept"

            if decision != "accept":
                skipped.append({"word": word, "row": row_num, "reason": f"decision={decision}"})
                continue

            accepted.append(_word_record(word, dict(row)))

    return accepted, skipped


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def load_words(contract):
    """
    Load accepted words based on resolved input contract.

    Returns:
        accepted (list[dict]): word records ready for preparation
        skipped (list[dict]): skipped records with reasons
    """
    input_type = contract.get("input_type")
    source_file = contract.get("source_file")

    if not input_type or not source_file:
        return [], [{"reason": "no_input_contract"}]

    if input_type == "jsonl":
        return _load_jsonl(source_file)
    elif input_type == "xlsx":
        return _load_xlsx(source_file)
    elif input_type == "csv":
        return _load_csv(source_file)
    else:
        return [], [{"reason": f"unknown_input_type:{input_type}"}]
