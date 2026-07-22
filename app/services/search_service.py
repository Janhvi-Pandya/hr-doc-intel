import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session

from app.config import settings
from app.models.document import Document
from app.schemas import SearchResponse, SearchResult

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model


def embed_text(text: str) -> list[float]:
    model = get_model()
    vector = model.encode(text, normalize_embeddings=True)
    return vector.tolist()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    a_arr = np.array(a)
    b_arr = np.array(b)
    dot = np.dot(a_arr, b_arr)
    norm = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
    if norm == 0:
        return 0.0
    return float(dot / norm)


def search_documents(
    db: Session, query: str, top_k: int = 5
) -> SearchResponse:
    query_embedding = embed_text(query)

    documents = db.query(Document).filter(
        Document.embedding_json.isnot(None)
    ).all()

    if not documents:
        return SearchResponse(
            results=[],
            escalated=True,
            message="No documents indexed yet. Please contact an admin.",
        )

    scored: list[tuple[Document, float]] = []
    for doc in documents:
        doc_emb = doc.embedding
        if doc_emb is None:
            continue
        score = _cosine_similarity(query_embedding, doc_emb)
        scored.append((doc, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    top = scored[:top_k]

    best_score = top[0][1] if top else 0.0
    escalated = best_score < settings.ESCALATION_THRESHOLD

    results = [
        SearchResult(
            document_id=doc.id,
            title=doc.title,
            category=doc.category,
            score=round(score, 4),
            snippet=doc.content[:200],
            escalated=escalated,
        )
        for doc, score in top
    ]

    message = None
    if escalated:
        message = (
            "Low confidence results. Your query has been escalated "
            "to HR for manual review."
        )

    return SearchResponse(
        results=results, escalated=escalated, message=message
    )
