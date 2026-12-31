from app.ai.parser import extract_education


def test_extract_education():
    edu = "M.S. in Data Science, Stanford University, 2023\nB.Tech in Computer Science, IIT Madras, 2021"
    entries = extract_education(edu, edu)
    assert len(entries) == 2
    assert entries[0]["year"] == "2023"
    assert entries[1]["year"] == "2021"
