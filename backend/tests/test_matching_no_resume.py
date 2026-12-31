from tests.conftest import register_and_headers


def test_matching_requires_resume(client):
    ch, _ = register_and_headers(client, "nr@test.ai", "Password123", "No Resume")
    assert client.get("/api/matching/recommendations", headers=ch).status_code == 400
