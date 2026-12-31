import io
import zipfile
from tests.conftest import register_and_headers


def test_zip_without_document_xml_rejected(client):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("hello.txt", "not a docx")
    headers, _ = register_and_headers(client, "noxml@test.ai", "Password123", "No XML")
    resp = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("spoof.docx", buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert resp.status_code == 400
