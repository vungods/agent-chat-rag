"""LangChain Embeddings service."""

import os

from langchain_openai import OpenAIEmbeddings

# Config
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")


def get_embeddings() -> OpenAIEmbeddings:
    """Get OpenAI embeddings instance."""
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=os.environ.get("OPENAI_API_KEY"),
    )


def embed_text(text: str) -> list[float]:
    """Embed a single text."""
    embeddings = get_embeddings()
    return embeddings.embed_query(text)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed multiple texts."""
    embeddings = get_embeddings()
    return embeddings.embed_documents(texts)
