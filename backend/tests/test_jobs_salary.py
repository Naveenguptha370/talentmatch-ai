from tests.conftest import register_and_headers


def test_min_salary_filter(client):
    rh, _ = register_and_headers(client, "rsal@test.ai", "Password123", "Rec Sal", role="recruiter", company_name="Co")
    client.post("/api/jobs", headers=rh, json={"title": "Junior Role", "company": "Co", "description": "Entry level engineering role with mentorship.", "location": "Remote", "salary_min": 50000, "salary_max": 65000})
    client.post("/api/jobs", headers=rh, json={"title": "Staff Role", "company": "Co", "description": "Staff engineering role leading architecture.", "location": "Remote", "salary_min": 170000, "salary_max": 220000})
    res = client.get("/api/jobs?min_salary=150000").json()
    assert len(res) == 1 and res[0]["title"] == "Staff Role"
