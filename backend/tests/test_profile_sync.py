from tests.conftest import register_and_headers


def test_profile_and_theme_persistence(client):
    h, _ = register_and_headers(client, "prof@test.ai", "Password123", "Prof User")
    upd = client.put("/api/users/profile", headers=h, json={
        "full_name": "Prof Updated", "headline": "AI Engineer", "years_experience": 5.5, "theme_preference": "dark"
    })
    assert upd.status_code == 200
    me = client.get("/api/users/profile", headers=h).json()
    assert me["full_name"] == "Prof Updated"
    assert me["profile"]["theme_preference"] == "dark"
    assert me["profile"]["years_experience"] == 5.5
