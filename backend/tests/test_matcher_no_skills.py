from app.ai.matcher import compute_job_match


def test_job_without_skill_tags():
    res = compute_job_match("Python FastAPI engineer", ["Python"], 2, "Engineer", "Build FastAPI services", None, [], 0, 5)
    assert 0 <= res["overall_score"] <= 100
    assert res["matched_skills"] == [] and res["missing_skills"] == []
