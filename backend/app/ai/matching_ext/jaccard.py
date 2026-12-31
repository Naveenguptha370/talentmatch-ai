"""Compute Jaccard similarity between candidate and job skill sets."""
from typing import Iterable


def jaccard_similarity(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = {x.lower() for x in a}, {x.lower() for x in b}
    if not sa and not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 4)
