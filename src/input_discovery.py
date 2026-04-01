"""
Step 1: Input file discovery.
Scans /input/ for supported upstream artifact files.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import INPUT_DIR


SUPPORTED_FILES = {
    "saas_words.jsonl": "jsonl",
    "saas_words_review.xlsx": "xlsx",
    "saas_words_review.csv": "csv",
    "run_summary.json": "run_summary",
}


def discover_inputs():
    """
    Scan INPUT_DIR for supported input files.

    Returns:
        discovered (dict): map from type key to absolute file path (or None)
        found_files (list): list of (type_key, path) for found files
    """
    discovered = {key: None for key in ("jsonl", "xlsx", "csv", "run_summary")}
    found_files = []

    if not os.path.isdir(INPUT_DIR):
        return discovered, found_files

    for fname in os.listdir(INPUT_DIR):
        fpath = os.path.join(INPUT_DIR, fname)
        if not os.path.isfile(fpath):
            continue
        type_key = SUPPORTED_FILES.get(fname)
        if type_key:
            discovered[type_key] = fpath
            found_files.append((type_key, fpath))

    return discovered, found_files
