from tests.conftest import register_and_headers


def test_corrupt_docx_rejected(client):
    headers, _ = register_and_headers(client, "badzip@test.ai", "Password123", "Bad Zip")
    resp = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("broken.docx", b"PK\x03\x04garbage", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert resp.status_code == 400
