"""RAG service using LangChain and Qdrant."""

import os

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

# Config
QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def get_embeddings() -> OpenAIEmbeddings:
    """Get embeddings model."""
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=os.environ.get("OPENAI_API_KEY"),
    )


def get_qdrant_client() -> QdrantClient:
    """Get Qdrant client."""
    return QdrantClient(url=QDRANT_URL)


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
    return chunks


def index_document(
    collection: str,
    content: str,
    metadata: dict = None,
) -> dict:
    """
    Index a document into Qdrant using LangChain.
    """
    chunks = chunk_text(content)
    if not chunks:
        return {"indexed": 0, "collection": collection, "start_id": 0, "end_id": 0}

    embeddings = get_embeddings()

    # Create Document objects with metadata
    base_metadata = metadata or {}
    documents = [
        Document(page_content=chunk, metadata={**base_metadata, "chunk_id": i})
        for i, chunk in enumerate(chunks)
    ]

    # Create vector store and add documents
    QdrantVectorStore.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=collection,
        url=QDRANT_URL,
    )

    return {
        "indexed": len(chunks),
        "collection": collection,
        "start_id": 0,
        "end_id": len(chunks) - 1,
    }


def search_documents(
    collection: str,
    query: str,
    top_k: int = 5,
) -> list[dict]:
    """
    Search for relevant documents using LangChain.
    """
    embeddings = get_embeddings()

    vectorstore = QdrantVectorStore.from_existing_collection(
        collection_name=collection,
        embedding=embeddings,
        url=QDRANT_URL,
    )

    results = vectorstore.similarity_search_with_score(query, k=top_k)

    return [
        {
            "id": i,
            "score": float(score),
            "text": doc.page_content,
            "metadata": doc.metadata,
        }
        for i, (doc, score) in enumerate(results)
    ]


def list_collections() -> list[str]:
    """List all collections."""
    client = get_qdrant_client()
    collections = client.get_collections()
    return [c.name for c in collections.collections]


def delete_collection(collection_name: str) -> bool:
    """Delete a collection."""
    client = get_qdrant_client()
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)
        return True
    return False
