"""
Step 6: Connector token insertion.
For each base combination, generates variants by inserting one connector token
at each possible position between adjacent base words.

Examples:
  ("merge", "pdf") + "for" at pos 0  → ["merge", "for", "pdf"]
  ("convert", "image", "text") + "to" at pos 1 → ["convert", "image", "to", "text"]

Also retains the base combination (no connector) as a direct variant.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CONNECTORS


def _build_pattern_type(n_words, connector_positions):
    """
    Build a pattern_type string from word count and connector insertion positions.

    connector_positions: list of 0-based indices in the base word list where a
    connector is inserted before that index (i.e., after word[pos-1]).
    """
    parts = ["word"] * n_words
    # Insert 'prep' tags from right to left so indices stay valid
    for pos in sorted(connector_positions, reverse=True):
        parts.insert(pos, "prep")
    return "+".join(parts)


def expand_with_connectors(base_combos):
    """
    Expand all base combinations with connector token variants.

    Returns:
        expanded (list[dict]): each item has:
            tokens, base_words, connector_tokens, pattern_type, generation_path
    """
    expanded = []

    for size_key, combos in base_combos.items():
        n_words = int(size_key[0])  # '2', '3', '4'

        for combo in combos:
            words = list(combo)

            # Direct (no connector)
            expanded.append({
                "tokens": words,
                "base_words": words,
                "connector_tokens": [],
                "pattern_type": "+".join(["word"] * n_words),
                "generation_path": f"{n_words}word_direct",
            })

            # One connector at each inter-word position
            for pos in range(1, n_words):          # insert before words[pos]
                for connector in CONNECTORS:
                    tokens = words[:pos] + [connector] + words[pos:]
                    expanded.append({
                        "tokens": tokens,
                        "base_words": words,
                        "connector_tokens": [connector],
                        "pattern_type": _build_pattern_type(n_words, [pos]),
                        "generation_path": f"{n_words}word_with_connector",
                    })

    return expanded
