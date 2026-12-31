from app.ai.embeddings import batch_tfidf_scores


def test_batch_tfidf_scores():
    assert batch_tfidf_scores("python", []) == []
    scores = batch_tfidf_scores("Python FastAPI SQL", ["Rust embedded kernel", "Python FastAPI REST API"])
    assert len(scores) == 2 and scores[1] > scores[0]
