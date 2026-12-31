"""Estimate rough character-pool password entropy in bits."""
import math


def estimate_entropy_bits(password: str) -> float:
    if not password:
        return 0.0
    pool = 0
    if any(c.islower() for c in password): pool += 26
    if any(c.isupper() for c in password): pool += 26
    if any(c.isdigit() for c in password): pool += 10
    if any(not c.isalnum() for c in password): pool += 32
    return round(len(password) * math.log2(max(1, pool)), 1)
