from tests.conftest import register_and_headers
from tests.test_resumes import SAMPLE_TEXT, _make_pdf_bytes


def test_recommendations_filters(client):
    rh, _ = register_and_headers(client, "rf@test.ai", "Password123", "Rec F", role="recruiter", company_name="Co")
    ch, _ = register_and_headers(client, "cf@test.ai", "Password123", "Cand F")
    client.post("/api/jobs", headers=rh, json={"title": "NY Dev", "company": "Co", "description": "Python FastAPI developer role in NYC.", "location": "New York", "employment_type": "full-time", "salary_min": 140000, "salary_max": 180000, "skills": [{"skill_name": "Python"}]})
    client.post("/api/jobs", headers=rh, json={"title": "Intern Role", "company": "Co", "description": "Python internship role remote.", "location": "Austin", "employment_type": "internship", "salary_min": 40000, "salary_max": 50000, "skills": [{"skill_name": "Python"}]})
    client.post("/api/resumes/upload", headers=ch, files={"file": ("r.pdf", _make_pdf_bytes(SAMPLE_TEXT), "application/pdf")})
    by_loc = client.get("/api/matching/recommendations?location=New%20York", headers=ch).json()
    assert len(by_loc) == 1 and by_loc[0]["job"]["title"] == "NY Dev"
    by_sal = client.get("/api/matching/recommendations?min_salary=100000", headers=ch).json()
    assert len(by_sal) == 1
    by_type = client.get("/api/matching/recommendations?employment_type=internship", headers=ch).json()
    assert len(by_type) == 1 and by_type[0]["job"]["title"] == "Intern Role"
