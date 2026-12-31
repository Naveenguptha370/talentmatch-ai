from tests.conftest import register_and_headers
from tests.test_resumes import SAMPLE_TEXT, _make_pdf_bytes


def test_switch_primary_resume(client):
    headers, _ = register_and_headers(client, "sw@test.ai", "Password123", "Switch User")
    pdf = _make_pdf_bytes(SAMPLE_TEXT)
    r1 = client.post("/api/resumes/upload", headers=headers, files={"file": ("a.pdf", pdf, "application/pdf")}).json()
    r2 = client.post("/api/resumes/upload", headers=headers, files={"file": ("b.pdf", pdf, "application/pdf")}).json()
    assert client.post(f"/api/resumes/{r2['id']}/primary", headers=headers).status_code == 200
    items = {x["id"]: x["is_primary"] for x in client.get("/api/resumes", headers=headers).json()}
    assert items[r2["id"]] is True and items[r1["id"]] is False
