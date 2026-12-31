import pytest


@pytest.mark.parametrize("bad_pwd", ["1234567", "onlylettersonly", "1234567890"])
def test_weak_password_rejected(client, bad_pwd):
    resp = client.post("/api/auth/register", json={
        "email": "weak@test.ai", "password": bad_pwd, "full_name": "Weak User", "role": "candidate"
    })
    assert resp.status_code == 422
