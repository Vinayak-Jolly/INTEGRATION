"""
vector.py

Lightweight vector storage and similarity search.
Used for agent memory and contextual recall.
"""

from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer


# Load embedding model once
_embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# In-memory vector store
# Each entry: (text, embedding)
_VECTOR_STORE: List[Tuple[str, np.ndarray]] = []


def add(text: str) -> None:
    """
    Stores a text entry with its embedding.
    """
    embedding = _embedding_model.encode(text)
    _VECTOR_STORE.append((text, embedding))


def search(query: str, k: int = 3) -> List[Tuple[str, float]]:
    """
    Returns top-k most similar stored texts to the query.
    Similarity is cosine similarity.
    """
    if not _VECTOR_STORE:
        return []

    query_embedding = _embedding_model.encode(query)

    results = []
    for text, embedding in _VECTOR_STORE:
        score = _cosine_similarity(query_embedding, embedding)
        results.append((text, score))

    results.sort(key=lambda x: x[1], reverse=True)
    return results[:k]


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Computes cosine similarity between two vectors.
    """
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)
