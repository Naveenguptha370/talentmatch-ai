import pytest


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/auth/me"),
    ("GET", "/api/resumes"),
    ("GET", "/api/jobs/saved"),
    ("GET", "/api/matching/recommendations"),
    ("GET", "/api/applications"),
    ("GET", "/api/notifications"),
    ("GET", "/api/dashboard/candidate"),
])
def test_protected_routes_return_401(client, method, path):
    assert client.request(method, path).status_code == 401
