"""Clamp extremely large text payloads prior to NLP vectorization."""


def truncate_text(text: str, max_chars: int = 25000) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars]
