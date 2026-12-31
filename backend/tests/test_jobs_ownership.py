from tests.conftest import register_and_headers


def test_cross_recruiter_job_mutation_blocked(client):
    r1, _ = register_and_headers(client, "ro1@test.ai", "Password123", "Rec One", role="recruiter", company_name="A")
    r2, _ = register_and_headers(client, "ro2@test.ai", "Password123", "Rec Two", role="recruiter", company_name="B")
    jid = client.post("/api/jobs", headers=r1, json={"title": "Protected Job", "company": "Acme", "description": "Owned strictly by Rec One account.", "location": "Remote"}).json()["id"]
    assert client.put(f"/api/jobs/{jid}", headers=r2, json={"title": "Hijacked"}).status_code == 403
    assert client.delete(f"/api/jobs/{jid}", headers=r2).status_code == 403
