from tests.conftest import register_and_headers


def test_empty_candidate_dashboard(client):
    h, _ = register_and_headers(client, "empd@test.ai", "Password123", "Empty Dash")
    d = client.get("/api/dashboard/candidate", headers=h)
    assert d.status_code == 200
    data = d.json()
    assert data["uploaded_resumes"] == 0 and data["resume_score"] is None and data["top_matches"] == []
