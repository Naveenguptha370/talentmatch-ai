from app.ai.parser import estimate_years_experience


def test_overlapping_ranges_merged():
    exp = "Role A | 2020 - 2023\nRole B | 2021 - 2024"
    years = estimate_years_experience(exp, exp)
    assert years == 4.0


def test_explicit_years_phrase():
    assert estimate_years_experience("Software engineer with 6+ years of experience", "") >= 6.0
