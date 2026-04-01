"""
Step 4: Word normalization and deduplication.
Produces a clean, deduplicated word set for combination generation.
"""
import os
import sys
import re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _normalize(word):
    """Lowercase, strip whitespace, collapse internal spaces."""
    return re.sub(r"\s+", " ", word.lower().strip())


def prepare_words(raw_words):
    """
    Normalize and deduplicate word records.

    Returns:
        prepared (list[dict]): deduplicated, normalized word records
        duplicates (list[dict]): records that were removed as duplicates
    """
    seen = set()
    prepared = []
    duplicates = []

    for rec in raw_words:
        raw = rec.get("normalized_word") or rec.get("word", "")
        norm = _normalize(raw)
        if not norm:
            continue

        if norm in seen:
            duplicates.append({"word": norm, "reason": "duplicate"})
            continue

        seen.add(norm)
        prepared.append({**rec, "normalized_word": norm})

    return prepared, duplicates
