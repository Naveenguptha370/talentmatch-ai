from tests.conftest import register_and_headers


def test_admin_user_filtering_and_role_update(client, admin_user):
    _, cand = register_and_headers(client, "modme@test.ai", "Password123", "Mod Candidate")
    ah = {"Authorization": "Bearer " + client.post("/api/auth/login", json={"email": "admin@test.ai", "password": "Admin@1234"}).json()["access_token"]}
    found = client.get("/api/admin/users?q=modme", headers=ah).json()
    assert len(found) == 1
    upd = client.put(f"/api/admin/users/{cand['id']}", headers=ah, json={"role": "recruiter", "is_active": False})
    assert upd.status_code == 200 and upd.json()["role"] == "recruiter" and upd.json()["is_active"] is False
