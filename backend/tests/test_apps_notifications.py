from tests.conftest import register_and_headers


def test_application_creates_notifications(client):
    rh, _ = register_and_headers(client, "rn@test.ai", "Password123", "Rec N", role="recruiter", company_name="N")
    ch, _ = register_and_headers(client, "cn@test.ai", "Password123", "Cand N")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Notify Role", "company": "NotifyCo", "description": "Role for testing automatic notifications.", "location": "Remote"}).json()["id"]
    aid = client.post("/api/applications", headers=ch, json={"job_id": jid}).json()["id"]
    assert any("new candidate" in n["title"].lower() for n in client.get("/api/notifications", headers=rh).json())
    client.put(f"/api/applications/{aid}/status", headers=rh, json={"status": "interview"})
    assert any("interview" in n["title"].lower() for n in client.get("/api/notifications", headers=ch).json())
