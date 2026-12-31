from tests.conftest import register_and_headers


def test_admin_hides_and_restores_job(client, admin_user):
    rh, _ = register_and_headers(client, "rmod@test.ai", "Password123", "Rec Mod", role="recruiter", company_name="ModCo")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Moderated Job", "company": "ModCo", "description": "Job listing for moderation visibility check.", "location": "Remote"}).json()["id"]
    ah = {"Authorization": "Bearer " + client.post("/api/auth/login", json={"email": "admin@test.ai", "password": "Admin@1234"}).json()["access_token"]}
    assert len(client.get("/api/jobs").json()) == 1
    assert client.put(f"/api/admin/jobs/{jid}/moderate", headers=ah, json={"is_active": False}).status_code == 200
    assert len(client.get("/api/jobs").json()) == 0
    assert client.put(f"/api/admin/jobs/{jid}/moderate", headers=ah, json={"is_active": True}).status_code == 200
    assert len(client.get("/api/jobs").json()) == 1
