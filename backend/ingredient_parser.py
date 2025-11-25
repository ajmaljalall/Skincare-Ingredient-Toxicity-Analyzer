# backend/ingredient_parser.py
import re

def parse_ingredient_list(text):
    if not text:
        return []
    text = text.replace("\n", ",")
    text = re.sub(r"Ingredients?:", "", text, flags=re.I)
    # split
    parts = [p.strip() for p in text.split(",") if p.strip()]
    cleaned = []
    for p in parts:
        # remove parenthesis, brackets, and braces
        p2 = re.sub(r"[\(\)\[\]\{\}]", "", p).strip()
        # remove numbers / percentages
        p2 = re.sub(r"\d+%?", "", p2).strip()
        # remove extra symbols at start/end
        p2 = re.sub(r"^[^a-zA-Z]+|[^a-zA-Z]+$", "", p2).strip()
        if p2:
            cleaned.append(p2)
    # reduce duplicates while preserving order
    seen = set()
    out = []
    for item in cleaned:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out
