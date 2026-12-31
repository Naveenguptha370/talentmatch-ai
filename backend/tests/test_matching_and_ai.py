from app.ai.analyzer import analyze_resume
from app.ai.matcher import compute_job_match
from app.ai.parser import extract_skills_with_metadata, split_sections


def test_hybrid_matcher_ranks_relevant_job_higher():
    resume_text = "Experienced Python FastAPI React TypeScript PostgreSQL Docker engineer with 4 years of REST API development."
    resume_skills = ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "REST API"]

    strong_match = compute_job_match(
        resume_text=resume_text,
        resume_skills=resume_skills,
        candidate_years=4.0,
        job_title="Full-Stack Python & React Engineer",
        job_description="Build FastAPI REST APIs, React TypeScript UIs, PostgreSQL databases, and Docker containers.",
        job_requirements="3+ years Python, FastAPI, React, TypeScript, Docker.",
        job_skills=[
            {"skill_name": "Python", "is_required": True, "weight": 1.3},
            {"skill_name": "FastAPI", "is_required": True, "weight": 1.3},
            {"skill_name": "React", "is_required": True, "weight": 1.0},
            {"skill_name": "Docker", "is_required": True, "weight": 1.0},
        ],
        experience_min=2.0,
        experience_max=6.0,
    )

    weak_match = compute_job_match(
        resume_text=resume_text,
        resume_skills=resume_skills,
        candidate_years=4.0,
        job_title="Embedded C++ Firmware Engineer",
        job_description="Develop bare-metal drivers in C++ and Rust for ARM microcontrollers.",
        job_requirements="7+ years C++, Rust, Linux kernel.",
        job_skills=[
            {"skill_name": "C++", "is_required": True, "weight": 1.3},
            {"skill_name": "Rust", "is_required": True, "weight": 1.3},
            {"skill_name": "Linux", "is_required": True, "weight": 1.0},
        ],
        experience_min=7.0,
        experience_max=12.0,
    )

    assert strong_match["overall_score"] > weak_match["overall_score"] + 30
    assert strong_match["skill_match_score"] == 100.0
    assert len(weak_match["missing_skills"]) == 3
    assert "Overall" in strong_match["explanation"]


def test_analyzer_scores_and_disclaimer():
    text = """Jane Doe
jane@example.com | 555-123-4567 | github.com/janedoe

Summary
Backend engineer with 3 years of experience.

Skills
Python, SQL, FastAPI, Git, Communication

Experience
Backend Dev | Acme | 2022 - 2025
- Designed APIs reducing latency by 40%.
- Automated tests cutting bugs by 25%.

Education
B.S. Computer Science, MIT, 2022
"""
    sections = split_sections(text)
    skills = extract_skills_with_metadata(text, sections)
    parsed = {
        "contact": {"email": "jane@example.com", "phone": "555-123-4567", "github": "github.com/janedoe"},
        "sections_detected": list(sections.keys()),
        "education": [{"entry": "B.S. Computer Science, MIT, 2022", "year": "2022"}],
        "experience": ["Designed APIs reducing latency by 40%."],
        "projects": [],
        "certifications": [],
        "estimated_years_experience": 3.0,
    }
    res = analyze_resume(text, parsed, skills)
    assert res["overall_score"] > 50
    assert res["ats_indicators"]["has_email"] is True
    assert "NOT a guarantee" in res["disclaimer"]
