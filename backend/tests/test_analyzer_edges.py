from app.ai.analyzer import analyze_resume


def test_minimal_resume_scores_bounded():
    res = analyze_resume("Hello world", {"sections_detected": [], "contact": {}}, [])
    assert 0 <= res["overall_score"] <= 100
    assert any("brief" in msg.lower() for msg in res["formatting_feedback"])
    assert res["ats_indicators"]["has_email"] is False
