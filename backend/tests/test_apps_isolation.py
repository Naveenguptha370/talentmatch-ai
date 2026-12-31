from tests.conftest import register_and_headers


def test_recruiter_application_isolation(client):
    r1, _ = register_and_headers(client, "ra1@test.ai", "Password123", "Rec A1", role="recruiter", company_name="A")
    r2, _ = register_and_headers(client, "ra2@test.ai", "Password123", "Rec A2", role="recruiter", company_name="B")
    ch, _ = register_and_headers(client, "ca1@test.ai", "Password123", "Cand A1")
    jid = client.post("/api/jobs", headers=r1, json={"title": "Isolated Job", "company": "Acme", "description": "Job listing belonging strictly to Rec A1.", "location": "Remote"}).json()["id"]
    aid = client.post("/api/applications", headers=ch, json={"job_id": jid}).json()["id"]
    assert client.get("/api/applications", headers=r2).json() == []
    assert client.put(f"/api/applications/{aid}/status", headers=r2, json={"status": "rejected"}).status_code == 403
