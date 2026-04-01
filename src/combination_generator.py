"""
Step 5: Raw 2/3/4-word base combination generation.
Uses itertools to produce ordered tuples of base content words:
  - 2-word: permutations(2)  — both (a,b) and (b,a) are separate products
  - 3-word: combinations(3)  — maintain input list order
  - 4-word: combinations(4)  — maintain input list order
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import MAX_2WORD_BASE, MAX_3WORD_BASE, MAX_4WORD_BASE


def generate_combinations(prepared_words):
    """
    Generate raw 2/3/4-word base combination tuples.

    Returns:
        base_combos (dict): {'2word': [...], '3word': [...], '4word': [...]}
        word_meta (dict): normalized_word → full word record
    """
    word_list = [w["normalized_word"] for w in prepared_words]
    word_meta = {w["normalized_word"]: w for w in prepared_words}

    base_combos = {"2word": [], "3word": [], "4word": []}

    # 2-word: permutations (both orderings)
    for count, combo in enumerate(itertools.permutations(word_list, 2)):
        if count >= MAX_2WORD_BASE:
            break
        base_combos["2word"].append(combo)

    # 3-word: combinations (single ordering per subset)
    for count, combo in enumerate(itertools.combinations(word_list, 3)):
        if count >= MAX_3WORD_BASE:
            break
        base_combos["3word"].append(combo)

    # 4-word: combinations (single ordering per subset)
    for count, combo in enumerate(itertools.combinations(word_list, 4)):
        if count >= MAX_4WORD_BASE:
            break
        base_combos["4word"].append(combo)

    return base_combos, word_meta
