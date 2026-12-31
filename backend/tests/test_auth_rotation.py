def test_refresh_rotates_and_revokes_previous_token(client):
    reg = client.post("/api/auth/register", json={
        "email": "rot@test.ai", "password": "Password123", "full_name": "Rot User", "role": "candidate"
    })
    first_cookie = reg.cookies.get("tm_refresh_token")
    assert first_cookie
    ref = client.post("/api/auth/refresh")
    assert ref.status_code == 200
    second_cookie = ref.cookies.get("tm_refresh_token")
    assert second_cookie and second_cookie != first_cookie
    # Replaying old cookie must fail
    replay = client.post("/api/auth/refresh", cookies={"tm_refresh_token": first_cookie})
    assert replay.status_code == 401
