from sqlalchemy import select
from app.models.application import Application
from app.models.job import JobSkill
from tests.conftest import register_and_headers


def test_job_delete_cascades_children(client, db_session):
    rh, _ = register_and_headers(client, "rcd@test.ai", "Password123", "Rec CD", role="recruiter", company_name="C")
    ch, _ = register_and_headers(client, "ccd@test.ai", "Password123", "Cand CD")
    jid = client.post("/api/jobs", headers=rh, json={"title": "Temp Job", "company": "CascadeCo", "description": "Temporary job to verify SQLite FK cascade.", "location": "Remote", "skills": [{"skill_name": "Python"}]}).json()["id"]
    client.post("/api/applications", headers=ch, json={"job_id": jid})
    assert client.delete(f"/api/jobs/{jid}", headers=rh).status_code == 200
    assert db_session.scalars(select(JobSkill).where(JobSkill.job_id == jid)).all() == []
    assert db_session.scalars(select(Application).where(Application.job_id == jid)).all() == []
