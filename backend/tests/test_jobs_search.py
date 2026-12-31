from tests.conftest import register_and_headers


def test_public_job_search(client):
    rh, _ = register_and_headers(client, "rjs@test.ai", "Password123", "Rec JS", role="recruiter", company_name="SearchCo")
    client.post("/api/jobs", headers=rh, json={"title": "React Architect", "company": "SearchCo", "description": "Design scalable React and TypeScript interfaces.", "location": "Seattle"})
    client.post("/api/jobs", headers=rh, json={"title": "SQL DBA", "company": "SearchCo", "description": "Administer PostgreSQL production clusters.", "location": "Denver"})
    assert len(client.get("/api/jobs").json()) == 2
    assert len(client.get("/api/jobs?q=React").json()) == 1
