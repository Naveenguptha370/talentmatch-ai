from app.utils.section_stats import section_completeness


def test_section_completeness():
    res = section_completeness({"sections_detected": ["summary", "skills", "experience"]})
    assert res["completeness_pct"] == 50.0
    assert "education" in res["missing"]
