from app.ai.embeddings import compute_tfidf_cosine


def test_tfidf_cosine_bounds():
    assert compute_tfidf_cosine("", "python developer") == 0.0
    same = compute_tfidf_cosine("Python FastAPI SQL Docker", "Python FastAPI SQL Docker")
    assert 0.99 <= same <= 1.0
