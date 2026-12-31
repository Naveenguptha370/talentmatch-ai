from app.ai.parser import extract_skills_with_metadata, split_sections


def test_alias_extraction():
    text = "Skills\njs, ts, postgres, k8s, ml, sklearn, spacy, reactjs, nodejs"
    found = {s["skill_name"] for s in extract_skills_with_metadata(text, split_sections(text))}
    for expected in ("JavaScript", "TypeScript", "PostgreSQL", "Kubernetes", "Machine Learning", "Scikit-learn", "spaCy", "React", "Node.js"):
        assert expected in found
