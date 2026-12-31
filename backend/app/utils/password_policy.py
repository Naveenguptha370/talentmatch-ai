"""Password policy checks for account security."""
from typing import Dict, List

SPECIAL_CHARS = set("!@#$%^&*()-_=+[]{}|;:,.<>?/")


def evaluate_password(password: str) -> Dict[str, object]:
    issues: List[str] = []
    if len(password) < 8:
        issues.append("Password must be at least 8 characters long.")
    if not any(c.isalpha() for c in password):
        issues.append("Password must include at least one letter.")
    if not any(c.isdigit() for c in password):
        issues.append("Password must include at least one digit.")
    score = sum([
        len(password) >= 8,
        len(password) >= 12,
        any(c.isupper() for c in password) and any(c.islower() for c in password),
        any(c.isdigit() for c in password),
        any(c in SPECIAL_CHARS for c in password),
    ])
    label = "strong" if score >= 4 else "medium" if score >= 2 else "weak"
    return {"valid": len(issues) == 0, "score": score, "strength": label, "issues": issues}
