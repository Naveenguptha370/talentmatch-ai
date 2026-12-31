from app.ai.embeddings import compute_semantic_similarity


def test_semantic_fallback():
    score, backend = compute_semantic_similarity("", "react")
    assert score == 0.0 and backend == "none"
    s2, b2 = compute_semantic_similarity("React TypeScript frontend", "React TypeScript UI developer")
    assert 0.0 < s2 <= 1.0
    assert b2 in {"sentence-transformers", "char-ngram-tfidf-fallback"}
