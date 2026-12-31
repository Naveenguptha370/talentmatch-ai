from app.ai.matcher import compute_job_match


def test_explanation_contains_weights_and_skills():
    skills = [{"skill_name": "React", "is_required": True, "weight": 1.0}, {"skill_name": "GraphQL", "is_required": False, "weight": 1.0}]
    res = compute_job_match("React engineer", ["React"], 3, "FE", "React GraphQL", None, skills, 1, 5)
    exp = res["explanation"]
    assert "40%" in exp and "25%" in exp and "20%" in exp and "15%" in exp
    assert "React" in exp and "GraphQL" in exp
