import io
import docx
import pymupdf

from tests.conftest import register_and_headers


def _make_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _make_docx_bytes(text: str) -> bytes:
    document = docx.Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


SAMPLE_TEXT = """Jordan Lee
jordan.lee@example.com | +1 415 555 0144 | github.com/jordanlee

Professional Summary
Full-stack engineer with 3 years of experience building React, TypeScript, Python, and FastAPI systems.

Skills
Python, FastAPI, React, TypeScript, SQL, Docker, Git, Pytest, Communication, Problem Solving

Work Experience
Software Engineer | Nimbus Tech | 2022 - 2025
- Built REST APIs with FastAPI and SQLAlchemy serving 20,000+ users.
- Reduced API latency by 35% using query indexing.

Education
B.S. Computer Science, State University, 2022
"""


def test_upload_parse_analyze_and_delete_pdf_resume(client):
    headers, _ = register_and_headers(client, "cand1@test.ai", "Password123", "Jordan Lee")
    pdf_bytes = _make_pdf_bytes(SAMPLE_TEXT)

    up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("jordan_resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 201, up.text
    resume = up.json()
    assert resume["file_type"] == "pdf"
    assert resume["is_primary"] is True
    skill_names = {s["skill_name"] for s in resume["extracted_skills"]}
    assert "Python" in skill_names
    assert "FastAPI" in skill_names
    assert "React" in skill_names
    assert resume["analysis"] is not None
    assert 0 <= resume["analysis"]["overall_score"] <= 100
    assert "not a guarantee" in resume["analysis"]["disclaimer"].lower()

    rid = resume["id"]
    # Improvement assistant works and warns against fabrication
    imp = client.post(f"/api/resumes/{rid}/improve", headers=headers)
    assert imp.status_code == 200
    assert "never add" in imp.json()["non_fabrication_notice"].lower()

    # Another user cannot access private resume
    other_headers, _ = register_and_headers(client, "intruder@test.ai", "Password123", "Other User")
    assert client.get(f"/api/resumes/{rid}", headers=other_headers).status_code == 403
    assert client.get(f"/api/resumes/{rid}/download", headers=other_headers).status_code == 403

    # Owner can delete
    assert client.delete(f"/api/resumes/{rid}", headers=headers).status_code == 200
    assert client.get(f"/api/resumes/{rid}", headers=headers).status_code == 404


def test_upload_docx_and_reject_invalid_files(client):
    headers, _ = register_and_headers(client, "cand2@test.ai", "Password123", "Taylor Kim")

    docx_bytes = _make_docx_bytes(SAMPLE_TEXT)
    ok = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("taylor.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert ok.status_code == 201, ok.text
    assert ok.json()["file_type"] == "docx"

    # Reject unsupported extension
    bad_ext = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("malware.exe", b"MZ1234", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Reject spoofed PDF magic bytes
    fake_pdf = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"NOT A REAL PDF FILE", "application/pdf")},
    )
    assert fake_pdf.status_code == 400
