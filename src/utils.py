"""
Shared utility functions for file I/O and formatting.
"""
import json
import os


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def read_jsonl(path):
    """Read a JSONL file and return a list of dicts."""
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                # Log and skip malformed lines
                records.append({"_parse_error": str(e), "_line": line_num})
    return records


def write_jsonl(path, records):
    """Write a list of dicts to a JSONL file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def write_json(path, data):
    """Write a dict to a pretty-printed JSON file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read_json(path):
    """Read and return a JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def make_combination_id(counter):
    """Generate a zero-padded combination ID."""
    return f"cmb_{counter:08d}"


def title_case_saas(tokens, lowercase_words):
    """
    Convert a token list to SaaS-style title case.
    First token is always capitalized; connector tokens stay lowercase.

    Example: ["merge", "for", "pdf"] → "Merge for PDF"
    """
    result = []
    for i, token in enumerate(tokens):
        t = token.lower()
        if i == 0:
            result.append(t.capitalize())
        elif t in lowercase_words:
            result.append(t)
        else:
            result.append(t.upper() if len(t) <= 3 else t.capitalize())
    return " ".join(result)


def parse_list_field(value):
    """
    Parse a field that might be a JSON list string, comma-separated string,
    or already a list.
    """
    if value is None:
        return []
    if isinstance(value, list):
        return value
    s = str(value).strip()
    if not s:
        return []
    if s.startswith("["):
        try:
            return json.loads(s)
        except (json.JSONDecodeError, ValueError):
            pass
    return [x.strip() for x in s.split(",") if x.strip()]
