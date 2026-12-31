from app.ai.skill_lookup import list_skills_by_category, resolve_canonical_skill


def test_skill_lookup():
    assert resolve_canonical_skill("k8s") == "Kubernetes"
    assert resolve_canonical_skill("postgres") == "PostgreSQL"
    assert resolve_canonical_skill("unknown-xyz-tool") is None
    soft = list_skills_by_category("soft")
    assert "Communication" in soft and "Leadership" in soft
