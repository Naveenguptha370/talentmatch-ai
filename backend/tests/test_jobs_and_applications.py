from tests.conftest import register_and_headers
from tests.test_resumes import _make_pdf_bytes, SAMPLE_TEXT


def test_full_job_match_apply_and_dashboard_workflow(client, admin_user):
    rec_headers, _ = register_and_headers(client, "rec@test.ai", "Password123", "Sam Recruiter", role="recruiter", company_name="Acme AI")
    cand_headers, _ = register_and_headers(client, "cand@test.ai", "Password123", "Jordan Candidate", role="candidate")

    # Candidate cannot create jobs (RBAC check)
    forbidden_job = client.post(
        "/api/jobs",
        headers=cand_headers,
        json={
            "title": "Should Fail",
            "company": "Nope",
            "description": "This should return 403 Forbidden for candidate users.",
            "location": "Remote",
        },
    )
    assert forbidden_job.status_code == 403

    # Recruiter creates a job
    job_resp = client.post(
        "/api/jobs",
        headers=rec_headers,
        json={
            "title": "Full-Stack FastAPI Engineer",
            "company": "Acme AI",
            "description": "Build modern web apps using Python, FastAPI, React, TypeScript, and Docker.",
            "location": "Remote",
            "is_remote": True,
            "employment_type": "full-time",
            "experience_min": 1,
            "experience_max": 5,
            "salary_min": 120000,
            "salary_max": 160000,
            "skills": [
                {"skill_name": "Python", "is_required": True, "weight": 1.3},
                {"skill_name": "FastAPI", "is_required": True, "weight": 1.3},
                {"skill_name": "React", "is_required": True, "weight": 1.0},
            ],
        },
    )
    assert job_resp.status_code == 201, job_resp.text
    job_id = job_resp.json()["id"]

    # Candidate uploads resume
    up = client.post(
        "/api/resumes/upload",
        headers=cand_headers,
        files={"file": ("resume.pdf", _make_pdf_bytes(SAMPLE_TEXT), "application/pdf")},
    )
    assert up.status_code == 201

    # Matching recommendations rank the job
    recs = client.get("/api/matching/recommendations", headers=cand_headers)
    assert recs.status_code == 200
    assert len(recs.json()) == 1
    assert recs.json()[0]["job_id"] == job_id
    assert recs.json()[0]["overall_score"] > 50

    # Candidate applies
    app_resp = client.post(
        "/api/applications",
        headers=cand_headers,
        json={"job_id": job_id, "cover_letter": "Excited to contribute!"},
    )
    assert app_resp.status_code == 201
    app_id = app_resp.json()["id"]

    # Duplicate application returns 409
    assert client.post("/api/applications", headers=cand_headers, json={"job_id": job_id}).status_code == 409

    # Recruiter shortlists candidate
    upd = client.put(
        f"/api/applications/{app_id}/status",
        headers=rec_headers,
        json={"status": "shortlisted", "recruiter_notes": "Great fit"},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "shortlisted"

    # Dashboards return live counts
    cand_dash = client.get("/api/dashboard/candidate", headers=cand_headers)
    assert cand_dash.status_code == 200
    assert cand_dash.json()["shortlisted_count"] == 1

    rec_dash = client.get("/api/dashboard/recruiter", headers=rec_headers)
    assert rec_dash.status_code == 200
    assert rec_dash.json()["shortlisted_candidates"] == 1

    # Non-admin blocked from admin endpoint
    assert client.get("/api/dashboard/admin", headers=cand_headers).status_code == 403

    # Admin login and access admin dashboard & logs
    admin_login = client.post("/api/auth/login", json={"email": "admin@test.ai", "password": "Admin@1234"})
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}
    adm_dash = client.get("/api/dashboard/admin", headers=admin_headers)
    assert adm_dash.status_code == 200
    assert adm_dash.json()["total_users"] == 3
    assert adm_dash.json()["total_jobs"] == 1

    logs = client.get("/api/admin/activity-logs", headers=admin_headers)
    assert logs.status_code == 200
    assert len(logs.json()) >= 3


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["database"] == "ok"


def test_recruiter_resume_access_and_job_edit(client):
    rec_headers, _ = register_and_headers(client, "rec2@test.ai", "Password123", "Rec One", role="recruiter", company_name="Beta Corp")
    other_rec_headers, _ = register_and_headers(client, "rec3@test.ai", "Password123", "Rec Other", role="recruiter", company_name="Gamma Corp")
    cand_headers, _ = register_and_headers(client, "cand_r@test.ai", "Password123", "Cand One", role="candidate")

    job_id = client.post(
        "/api/jobs",
        headers=rec_headers,
        json={
            "title": "Python API Developer",
            "company": "Beta Corp",
            "description": "Develop Python FastAPI services and PostgreSQL schemas.",
            "location": "Remote",
            "skills": [{"skill_name": "Python", "is_required": True, "weight": 1.0}],
        },
    ).json()["id"]

    # Recruiter can update own job listing
    upd = client.put(
        f"/api/jobs/{job_id}",
        headers=rec_headers,
        json={"title": "Senior Python API Developer", "is_active": True},
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "Senior Python API Developer"

    # Candidate uploads resume and applies
    resume_id = client.post(
        "/api/resumes/upload",
        headers=cand_headers,
        files={"file": ("cand_one.pdf", _make_pdf_bytes(SAMPLE_TEXT), "application/pdf")},
    ).json()["id"]

    # Before applying, recruiter cannot access candidate's private resume
    assert client.get(f"/api/resumes/{resume_id}/download", headers=rec_headers).status_code == 403

    # After applying, the job's recruiter can download it, while unrelated recruiter stays blocked
    assert client.post("/api/applications", headers=cand_headers, json={"job_id": job_id}).status_code == 201
    assert client.get(f"/api/resumes/{resume_id}/download", headers=rec_headers).status_code == 200
    assert client.get(f"/api/resumes/{resume_id}/download", headers=other_rec_headers).status_code == 403
