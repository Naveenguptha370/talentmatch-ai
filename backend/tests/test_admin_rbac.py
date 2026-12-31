from tests.conftest import register_and_headers


def test_non_admins_blocked_from_admin_api(client):
    ch, _ = register_and_headers(client, "ca@test.ai", "Password123", "Cand A")
    rh, _ = register_and_headers(client, "ra@test.ai", "Password123", "Rec A", role="recruiter", company_name="RecCo")
    for hdr in (ch, rh):
        for path in ("/api/admin/users", "/api/admin/jobs", "/api/admin/activity-logs", "/api/dashboard/admin"):
            assert client.get(path, headers=hdr).status_code == 403
