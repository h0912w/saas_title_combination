"""
Pipeline configuration.
All path and behavior constants are defined here.
"""
import os

# Base directory is the project root (parent of src/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_INTERMEDIATE_DIR = os.path.join(BASE_DIR, "output", "intermediate")
OUTPUT_FINAL_DIR = os.path.join(BASE_DIR, "output", "final")
OUTPUT_QA_DIR = os.path.join(BASE_DIR, "output", "qa")

PIPELINE_VERSION = "v1"

# Allowed connector tokens (허용 연결 토큰 목록)
CONNECTORS = [
    "for", "to", "with", "by", "via", "and", "or",
    "in", "of", "from", "as", "on", "at", "into",
    "plus", "meets",
]

# Words that stay lowercase in SaaS-style title case
LOWERCASE_IN_TITLE = {
    "for", "to", "with", "by", "via", "and", "or",
    "in", "of", "from", "as", "on", "at", "into",
    "the", "a", "an", "plus", "vs",
}

# Maximum base combinations per word-count tier (prevents combinatorial explosion)
MAX_2WORD_BASE = int(os.environ.get("MAX_2WORD_BASE", "50000"))
MAX_3WORD_BASE = int(os.environ.get("MAX_3WORD_BASE", "30000"))
MAX_4WORD_BASE = int(os.environ.get("MAX_4WORD_BASE", "10000"))
