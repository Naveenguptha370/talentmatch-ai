def test_recruiter_registration_creates_company(client):
    resp = client.post("/api/auth/register", json={
        "email": "hire@acme.ai", "password": "Password123", "full_name": "Hire Lead",
        "role": "recruiter", "company_name": "Acme Robotics", "company_website": "https://acme.ai"
    })
    assert resp.status_code == 201
    user = resp.json()["user"]
    assert user["role"] == "recruiter"
    assert user["recruiter_record"]["company_name"] == "Acme Robotics"
