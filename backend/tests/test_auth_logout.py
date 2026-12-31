def test_logout_revokes_refresh_cookie(client):
    reg = client.post("/api/auth/register", json={
        "email": "out@test.ai", "password": "Password123", "full_name": "Out User", "role": "candidate"
    })
    old_cookie = reg.cookies.get("tm_refresh_token")
    assert client.post("/api/auth/logout").status_code == 200
    assert client.post("/api/auth/refresh", cookies={"tm_refresh_token": old_cookie}).status_code == 401
