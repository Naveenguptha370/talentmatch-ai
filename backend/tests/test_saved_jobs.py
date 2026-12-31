from tests.conftest import register_and_headers


def test_save_and_unsave_job(client):
    rh, _ = register_and_headers(client, "rsv@test.ai", "Password123", "Rec SV", role="recruiter", company_name="Co")
    ch, _ = register_and_headers(client, "csv@test.ai", "Password123", "Cand SV")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Bookmark Role", "company": "Co", "description": "Role for testing saved job bookmarks.", "location": "Remote"}).json()["id"]
    assert client.post(f"/api/jobs/{jid}/save", headers=ch).status_code == 200
    assert len(client.get("/api/jobs/saved", headers=ch).json()) == 1
    assert client.post(f"/api/jobs/{jid}/save", headers=ch).status_code == 200
    assert len(client.get("/api/jobs/saved", headers=ch).json()) == 0
