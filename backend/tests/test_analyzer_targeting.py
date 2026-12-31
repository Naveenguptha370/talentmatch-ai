from app.ai.analyzer import analyze_resume


def test_target_job_keyword_scoring():
    skills = [{"skill_name": "Python", "category": "technical"}]
    res = analyze_resume(
        "Python developer",
        {"sections_detected": ["skills"], "contact": {}},
        skills,
        target_skills=["Python", "Kubernetes"],
    )
    assert res["keyword_score"] == 50.0
    assert res["missing_skills"] == ["Kubernetes"]
