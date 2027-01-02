"""Detect common spoken languages listed in resumes."""
from typing import List

KNOWN_LANGUAGES = ["English", "Spanish", "French", "German", "Mandarin", "Hindi", "Telugu", "Tamil", "Japanese", "Arabic", "Portuguese", "Korean"]


def extract_languages(text: str) -> List[str]:
    low = text.lower()
    return [lang for lang in KNOWN_LANGUAGES if lang.lower() in low]
