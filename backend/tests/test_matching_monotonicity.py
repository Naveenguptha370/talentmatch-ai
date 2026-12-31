from app.ai.matcher import compute_job_match


def test_skill_score_monotonic_when_adding_required_skill():
    skills = [{"skill_name": "Python", "is_required": True, "weight": 1.0}, {"skill_name": "Docker", "is_required": True, "weight": 1.0}]
    base = compute_job_match("Python", ["Python"], 3, "Eng", "Python Docker", None, skills, 1, 5)
    plus = compute_job_match("Python Docker", ["Python", "Docker"], 3, "Eng", "Python Docker", None, skills, 1, 5)
    assert plus["skill_match_score"] >= base["skill_match_score"]
