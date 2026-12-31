def test_register_login_refresh_logout_flow(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "alice@example.com",
            "password": "Password123",
            "full_name": "Alice Smith",
            "role": "candidate",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["email"] == "alice@example.com"
    assert data["user"]["role"] == "candidate"
    assert "tm_refresh_token" in reg.cookies

    headers = {"Authorization": f"Bearer {data['access_token']}"}
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Alice Smith"

    # Refresh rotates token cookie and issues new access token
    ref = client.post("/api/auth/refresh")
    assert ref.status_code == 200
    assert ref.json()["access_token"]

    # Logout revokes refresh token
    out = client.post("/api/auth/logout")
    assert out.status_code == 200

    # Duplicate email returns 409
    dup = client.post(
        "/api/auth/register",
        json={
            "email": "alice@example.com",
            "password": "Password123",
            "full_name": "Alice Duplicate",
            "role": "candidate",
        },
    )
    assert dup.status_code == 409


def test_login_invalid_credentials(client):
    resp = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "WrongPassword1"})
    assert resp.status_code == 401


def test_password_reset_flow(client):
    client.post(
        "/api/auth/register",
        json={"email": "reset@example.com", "password": "OldPassword1", "full_name": "Reset User", "role": "candidate"},
    )
    forgot = client.post("/api/auth/forgot-password", json={"email": "reset@example.com"})
    assert forgot.status_code == 200
    reset_token = forgot.json()["dev_reset_token"]
    assert reset_token

    reset = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token, "new_password": "NewPassword99"},
    )
    assert reset.status_code == 200

    # Old password fails, new works
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "OldPassword1"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "reset@example.com", "password": "NewPassword99"}).status_code == 200

    # Token reuse blocked
    assert client.post("/api/auth/reset-password", json={"token": reset_token, "new_password": "AnotherPassword9"}).status_code == 400
