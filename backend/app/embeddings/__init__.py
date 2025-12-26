"""
Embeddings module - OpenAI embeddings via LangChain.

Exports:
    - get_embeddings: Get embeddings model
    - embed_text: Embed single text
    - embed_texts: Embed multiple texts
"""

from .embeddings import embed_text, embed_texts, get_embeddings

__all__ = [
    "get_embeddings",
    "embed_text",
    "embed_texts",
]
