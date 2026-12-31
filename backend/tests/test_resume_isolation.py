from tests.conftest import register_and_headers
from tests.test_resumes import SAMPLE_TEXT, _make_pdf_bytes


def test_list_resumes_isolated_per_user(client):
    h1, _ = register_and_headers(client, "u1@test.ai", "Password123", "User One")
    h2, _ = register_and_headers(client, "u2@test.ai", "Password123", "User Two")
    client.post("/api/resumes/upload", headers=h1, files={"file": ("u1.pdf", _make_pdf_bytes(SAMPLE_TEXT), "application/pdf")})
    assert len(client.get("/api/resumes", headers=h1).json()) == 1
    assert len(client.get("/api/resumes", headers=h2).json()) == 0
