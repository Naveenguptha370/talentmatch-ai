from app.ai.parser import extract_certifications, extract_projects, split_sections


def test_projects_and_certifications():
    raw = "Projects\n- SmartMatcher API\n- ResumeViz UI\nCertifications\n- AWS Solutions Architect"
    secs = split_sections(raw)
    projects = extract_projects(secs.get("projects", ""))
    certs = extract_certifications(secs.get("certifications", ""))
    assert len(projects) == 2
    assert len(certs) == 1 and "AWS" in certs[0]
