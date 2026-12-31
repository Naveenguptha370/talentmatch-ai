import logging
from typing import List, Optional, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings

logger = logging.getLogger(__name__)

_st_model = None
_st_attempted = False


def _get_sentence_transformer():
    global _st_model, _st_attempted
    if _st_attempted:
        return _st_model
    _st_attempted = True
    if not settings.ENABLE_SENTENCE_TRANSFORMERS:
        return None
    try:
        from sentence_transformers import SentenceTransformer

        _st_model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL)
        logger.info("Loaded SentenceTransformer model: %s", settings.SENTENCE_TRANSFORMER_MODEL)
    except Exception as exc:
        logger.warning("SentenceTransformer unavailable, using TF-IDF/character semantic fallback: %s", exc)
        _st_model = None
    return _st_model


def compute_tfidf_cosine(doc_a: str, doc_b: str) -> float:
    if not doc_a.strip() or not doc_b.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform([doc_a, doc_b])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return max(0.0, min(1.0, sim))
    except ValueError:
        return 0.0


def compute_semantic_similarity(doc_a: str, doc_b: str) -> Tuple[float, str]:
    """Compute semantic similarity using Sentence-Transformers if enabled/available,
    otherwise fall back to a deterministic character/subword TF-IDF cosine vector."""
    if not doc_a.strip() or not doc_b.strip():
        return 0.0, "none"

    model = _get_sentence_transformer()
    if model is not None:
        try:
            embs = model.encode([doc_a[:4000], doc_b[:4000]], normalize_embeddings=True)
            sim = float(np.dot(embs[0], embs[1]))
            return max(0.0, min(1.0, sim)), "sentence-transformers"
        except Exception as exc:
            logger.warning("Embedding encode failed, using fallback: %s", exc)

    # Subword/char_wb n-gram TF-IDF captures morphological & partial semantic similarity offline
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    try:
        matrix = vec.fit_transform([doc_a.lower(), doc_b.lower()])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return max(0.0, min(1.0, sim)), "char-ngram-tfidf-fallback"
    except ValueError:
        return 0.0, "fallback"


def batch_tfidf_scores(query_doc: str, corpus_docs: List[str]) -> List[float]:
    if not query_doc.strip() or not corpus_docs:
        return [0.0 for _ in corpus_docs]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform([query_doc] + corpus_docs)
        sims = cosine_similarity(matrix[0:1], matrix[1:])[0]
        return [float(max(0.0, min(1.0, s))) for s in sims]
    except ValueError:
        return [0.0 for _ in corpus_docs]
