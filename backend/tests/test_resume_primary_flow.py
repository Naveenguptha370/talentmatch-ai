from tests.conftest import register_and_headers
from tests.test_resumes import SAMPLE_TEXT, _make_pdf_bytes


def test_delete_primary_promotes_secondary(client):
    headers, _ = register_and_headers(client, "prim@test.ai", "Password123", "Primary Test")
    pdf = _make_pdf_bytes(SAMPLE_TEXT)
    r1 = client.post("/api/resumes/upload", headers=headers, files={"file": ("one.pdf", pdf, "application/pdf")}).json()
    r2 = client.post("/api/resumes/upload", headers=headers, files={"file": ("two.pdf", pdf, "application/pdf")}).json()
    assert r1["is_primary"] is True and r2["is_primary"] is False
    client.delete(f"/api/resumes/{r1['id']}", headers=headers)
    remaining = client.get("/api/resumes", headers=headers).json()
    assert len(remaining) == 1 and remaining[0]["id"] == r2["id"] and remaining[0]["is_primary"] is True
