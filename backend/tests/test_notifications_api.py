from tests.conftest import register_and_headers


def test_notifications_read_and_isolation(client):
    h1, _ = register_and_headers(client, "nt1@test.ai", "Password123", "User One")
    h2, _ = register_and_headers(client, "nt2@test.ai", "Password123", "User Two")
    items = client.get("/api/notifications", headers=h1).json()
    assert len(items) >= 1
    nid = items[0]["id"]
    # User Two cannot mark User One notification read
    assert client.put(f"/api/notifications/{nid}/read", headers=h2).status_code == 404
    assert client.put(f"/api/notifications/{nid}/read", headers=h1).json()["is_read"] is True
    assert client.put("/api/notifications/read-all", headers=h1).status_code == 200
