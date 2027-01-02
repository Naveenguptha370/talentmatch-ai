"""LRU-cached regex compilation for repeated skill phrase lookups."""
import re
from functools import lru_cache


@lru_cache(maxsize=512)
def compile_phrase_pattern(phrase: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z0-9]){re.escape(phrase.lower())}(?![a-z0-9])")
