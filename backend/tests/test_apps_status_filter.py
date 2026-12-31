from tests.conftest import register_and_headers


def test_filter_applications_by_status(client):
    rh, _ = register_and_headers(client, "rsf@test.ai", "Password123", "Rec SF", role="recruiter", company_name="S")
    c1, _ = register_and_headers(client, "cs1@test.ai", "Password123", "Cand One")
    c2, _ = register_and_headers(client, "cs2@test.ai", "Password123", "Cand Two")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Filter App Job", "company": "StageCo", "description": "Job listing for testing status filtering.", "location": "Remote"}).json()["id"]
    a1 = client.post("/api/applications", headers=c1, json={"job_id": jid}).json()["id"]
    client.post("/api/applications", headers=c2, json={"job_id": jid})
    client.put(f"/api/applications/{a1}/status", headers=rh, json={"status": "shortlisted"})
    shortlisted = client.get("/api/applications?status=shortlisted", headers=rh).json()
    assert len(shortlisted) == 1 and shortlisted[0]["id"] == a1
