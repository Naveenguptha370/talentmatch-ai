from app.ai.matcher import compute_job_match


def test_required_skill_weighs_more():
    skills = [
        {"skill_name": "Python", "is_required": True, "weight": 1.0},
        {"skill_name": "Docker", "is_required": False, "weight": 1.0},
    ]
    has_req = compute_job_match("Python dev", ["Python"], 3, "Dev", "Python Docker", None, skills, 1, 5)
    has_opt = compute_job_match("Docker ops", ["Docker"], 3, "Dev", "Python Docker", None, skills, 1, 5)
    assert has_req["skill_match_score"] > has_opt["skill_match_score"]
