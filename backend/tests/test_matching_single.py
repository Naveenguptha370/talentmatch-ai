from tests.conftest import register_and_headers
from tests.test_resumes import SAMPLE_TEXT, _make_pdf_bytes


def test_single_job_match_persisted(client):
    rh, _ = register_and_headers(client, "rs@test.ai", "Password123", "Rec S", role="recruiter", company_name="Co")
    ch, _ = register_and_headers(client, "cs@test.ai", "Password123", "Cand S")
    jid = client.post("/api/jobs", headers=rh, json={"title": "API Dev", "company": "Co", "description": "Python FastAPI engineer building APIs.", "location": "Remote", "skills": [{"skill_name": "Python"}]}).json()["id"]
    client.post("/api/resumes/upload", headers=ch, files={"file": ("r.pdf", _make_pdf_bytes(SAMPLE_TEXT), "application/pdf")})
    m = client.get(f"/api/matching/{jid}", headers=ch)
    assert m.status_code == 200
    assert m.json()["job_id"] == jid and "overall_score" in m.json()
