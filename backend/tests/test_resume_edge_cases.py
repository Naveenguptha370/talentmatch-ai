from tests.conftest import register_and_headers


def test_empty_resume_upload_rejected(client):
    headers, _ = register_and_headers(client, "empty@test.ai", "Password123", "Empty Tester")
    resp = client.post("/api/resumes/upload", headers=headers, files={"file": ("empty.pdf", b"", "application/pdf")})
    assert resp.status_code == 400
