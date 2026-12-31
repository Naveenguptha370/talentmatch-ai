from tests.conftest import register_and_headers


def test_oversized_resume_returns_413(client):
    headers, _ = register_and_headers(client, "big@test.ai", "Password123", "Big File")
    big_pdf = b"%PDF-" + (b"0" * (6 * 1024 * 1024))
    resp = client.post("/api/resumes/upload", headers=headers, files={"file": ("huge.pdf", big_pdf, "application/pdf")})
    assert resp.status_code == 413
