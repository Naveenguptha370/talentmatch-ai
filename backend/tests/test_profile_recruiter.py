from tests.conftest import register_and_headers


def test_recruiter_updates_company(client):
    h, _ = register_and_headers(client, "rcp@test.ai", "Password123", "Rec Prof", role="recruiter", company_name="Old Co")
    upd = client.put("/api/users/profile", headers=h, json={"company_name": "New Co", "company_website": "https://newco.ai"})
    assert upd.status_code == 200
    assert upd.json()["recruiter_record"]["company_name"] == "New Co"
