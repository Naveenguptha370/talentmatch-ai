from tests.conftest import register_and_headers


def test_candidate_withdraw_only(client):
    rh, _ = register_and_headers(client, "rw@test.ai", "Password123", "Rec W", role="recruiter", company_name="W")
    ch, _ = register_and_headers(client, "cw@test.ai", "Password123", "Cand W")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Withdraw Test", "company": "WebCo", "description": "Job listing for testing application withdrawal.", "location": "Remote"}).json()["id"]
    aid = client.post("/api/applications", headers=ch, json={"job_id": jid}).json()["id"]
    assert client.put(f"/api/applications/{aid}/status", headers=ch, json={"status": "shortlisted"}).status_code == 403
    assert client.put(f"/api/applications/{aid}/status", headers=ch, json={"status": "withdrawn"}).status_code == 200
