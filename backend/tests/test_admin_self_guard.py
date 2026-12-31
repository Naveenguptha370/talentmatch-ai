def test_admin_cannot_self_suspend(client, admin_user):
    tok = client.post("/api/auth/login", json={"email": "admin@test.ai", "password": "Admin@1234"}).json()["access_token"]
    ah = {"Authorization": f"Bearer {tok}"}
    resp = client.put(f"/api/admin/users/{admin_user.id}", headers=ah, json={"is_active": False})
    assert resp.status_code == 400
