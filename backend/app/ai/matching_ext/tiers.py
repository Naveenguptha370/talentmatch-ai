"""Map numeric match percentages into qualitative hiring tiers."""


def match_tier(score: float) -> str:
    if score >= 80:
        return "Excellent Match"
    if score >= 65:
        return "Strong Match"
    if score >= 45:
        return "Moderate Match"
    return "Partial Match"
