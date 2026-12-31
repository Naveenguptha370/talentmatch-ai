from tests.conftest import register_and_headers


def test_remote_only_filter(client):
    rh, _ = register_and_headers(client, "rrm@test.ai", "Password123", "Rec RM", role="recruiter", company_name="Co")
    client.post("/api/jobs", headers=rh, json={"title": "Remote Dev", "company": "Co", "description": "Remote engineering role with distributed team.", "location": "Remote", "is_remote": True})
    client.post("/api/jobs", headers=rh, json={"title": "Onsite Dev", "company": "Co", "description": "In-office engineering role in Chicago office.", "location": "Chicago", "is_remote": False})
    res = client.get("/api/jobs?remote_only=true").json()
    assert len(res) == 1 and res[0]["is_remote"] is True
