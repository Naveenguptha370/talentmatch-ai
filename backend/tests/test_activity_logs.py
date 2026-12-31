from tests.conftest import register_and_headers


def test_candidate_activity_logged(client):
    h, _ = register_and_headers(client, "act@test.ai", "Password123", "Active User")
    client.post("/api/auth/login", json={"email": "act@test.ai", "password": "Password123"})
    dash = client.get("/api/dashboard/candidate", headers=h).json()
    actions = {a["action"] for a in dash["recent_activities"]}
    assert "user.register" in actions and "user.login" in actions
