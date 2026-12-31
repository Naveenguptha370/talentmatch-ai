import io
import docx
from app.ai.parser import extract_text_from_bytes


def test_docx_table_text_extraction():
    doc = docx.Document()
    doc.add_paragraph("Skills")
    tbl = doc.add_table(rows=1, cols=2)
    tbl.cell(0, 0).text = "Python"
    tbl.cell(0, 1).text = "Kubernetes"
    buf = io.BytesIO()
    doc.save(buf)
    text = extract_text_from_bytes(buf.getvalue(), "docx")
    assert "Python" in text and "Kubernetes" in text
