"""Redact sensitive keys before persisting JSON details."""
from typing import Any, Dict

SENSITIVE_KEYS = {"password", "token", "secret", "authorization", "cookie", "api_key"}


def redact_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in data.items():
        if any(s in k.lower() for s in SENSITIVE_KEYS):
            out[k] = "[REDACTED]"
        elif isinstance(v, dict):
            out[k] = redact_dict(v)
        else:
            out[k] = v
    return out
