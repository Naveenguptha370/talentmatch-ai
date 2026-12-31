"""Estimate primary engineering focus from extracted skill set."""
from typing import Dict, Iterable

CLUSTERS = {
    "frontend": {"react", "vue.js", "angular", "tailwind css", "vite", "css", "html", "typescript"},
    "backend": {"fastapi", "django", "flask", "node.js", "spring boot", "sqlalchemy", "rest api", "postgresql"},
    "data_ai": {"machine learning", "nlp", "pytorch", "tensorflow", "scikit-learn", "pandas", "spacy", "llms"},
    "devops_cloud": {"aws", "gcp", "azure", "docker", "kubernetes", "terraform", "ci/cd", "linux"},
}


def classify_archetype(skills: Iterable[str]) -> Dict[str, int]:
    sset = {s.lower() for s in skills}
    return {name: len(sset & members) for name, members in CLUSTERS.items()}
