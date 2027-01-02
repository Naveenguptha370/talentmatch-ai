"""Detect overly repeated phrases in resumes."""
from collections import Counter
from typing import Dict, List


def find_repeated_bigrams(text: str, min_count: int = 4) -> List[Dict[str, object]]:
    tokens = [t.lower().strip(".,;:()") for t in text.split() if len(t) > 2]
    bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
    counts = Counter(bigrams)
    return [{"phrase": p, "count": c} for p, c in counts.most_common(10) if c >= min_count]
