from app.ai.analyzer import analyze_resume


def test_long_resume_feedback():
    long_text = " ".join(["python"] * 1200)
    res = analyze_resume(long_text, {"sections_detected": ["skills"], "contact": {}}, [])
    assert any("1,100" in msg for msg in res["formatting_feedback"])
    assert res["ats_indicators"]["optimal_length"] is False
