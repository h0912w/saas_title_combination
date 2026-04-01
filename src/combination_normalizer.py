"""
Step 7: Combination deduplication and structuring.
- Deduplicates by normalized surface form
- Assigns sequential combination_ids
- Builds the full JSONL-ready record structure
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import make_combination_id, title_case_saas
from config import LOWERCASE_IN_TITLE, PIPELINE_VERSION


def normalize_combinations(expanded, word_meta):
    """
    Deduplicate expanded combinations and build structured records.

    Returns:
        accepted (list[dict]): unique, structured combination records
        rejected (list[dict]): duplicates with reason
    """
    seen = set()
    accepted = []
    rejected = []
    counter = 1

    for item in expanded:
        tokens = item["tokens"]
        norm_surface = " ".join(t.lower() for t in tokens)

        if norm_surface in seen:
            rejected.append({
                "normalized_surface_form": norm_surface,
                "tokens": tokens,
                "base_words": item["base_words"],
                "generation_path": item["generation_path"],
                "reason": "duplicate_surface_form",
            })
            continue

        seen.add(norm_surface)

        surface_form = title_case_saas(tokens, LOWERCASE_IN_TITLE)
        base_words = item["base_words"]

        # Build source_words from word_meta
        source_words = []
        for w in base_words:
            meta = word_meta.get(w, {})
            source_words.append({
                "word": meta.get("word", w),
                "normalized_word": w,
                "candidate_modes": meta.get("candidate_modes", []),
            })

        # Inherit risk_flags from all source words (deduplicated)
        risk_flags = []
        for w in base_words:
            meta = word_meta.get(w, {})
            risk_flags.extend(meta.get("risk_flags", []))
        risk_flags = sorted(set(risk_flags))

        accepted.append({
            "combination_id": make_combination_id(counter),
            "token_count": len(tokens),
            "tokens": tokens,
            "surface_form": surface_form,
            "normalized_surface_form": norm_surface,
            "base_words": base_words,
            "connector_tokens": item["connector_tokens"],
            "pattern_type": item["pattern_type"],
            "source_words": source_words,
            "generation_path": item["generation_path"],
            "validation": {"support": 0, "oppose": 0, "abstain": 0},
            "risk_flags": risk_flags,
            "pipeline_version": PIPELINE_VERSION,
        })
        counter += 1

    return accepted, rejected
