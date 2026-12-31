"""Compute section coverage indicators for parsed resumes."""
from typing import Any, Dict
from app.ai.taxonomy import CORE_SECTIONS


def section_completeness(parsed_data: Dict[str, Any]) -> Dict[str, object]:
    detected = set(parsed_data.get("sections_detected", []))
    present = [s for s in CORE_SECTIONS if s in detected]
    missing = [s for s in CORE_SECTIONS if s not in detected]
    pct = round((len(present) / len(CORE_SECTIONS)) * 100.0, 1)
    return {"present": present, "missing": missing, "completeness_pct": pct}
