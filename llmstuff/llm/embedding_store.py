"""
embedding_store.py

Abstraction layer over vector storage.
This prevents agent logic from depending on a specific vector backend.
"""

from typing import List, Tuple
from storage import vector


def store_memory(text: str) -> None:
    """
    Stores a piece of text into long-term memory.
    """
    if not text:
        return
    vector.add(text)


def retrieve_memory(query: str, k: int = 3) -> List[Tuple[str, float]]:
    """
    Retrieves top-k relevant memory entries for a query.
    """
    if not query:
        return []
    return vector.search(query, k=k)
