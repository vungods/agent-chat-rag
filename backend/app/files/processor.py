"""Document processor using Docling for text extraction and Qdrant for indexing.

This module handles:
1. Text extraction from PDF/DOCX using Docling
2. Markdown conversion
3. Chunking and indexing to Qdrant

TODO: Move to async worker for production.
"""

import logging
import os
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchValue

logger = logging.getLogger(__name__)

# Config
QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")
CHUNK_SIZE = 1000  # characters per chunk
CHUNK_OVERLAP = 100
USER_COLLECTION_PREFIX = "user_docs_"


def get_collection_name(user_id: str) -> str:
    """Get Qdrant collection name for a user."""
    return f"{USER_COLLECTION_PREFIX}{user_id}"


def get_embeddings() -> OpenAIEmbeddings:
    """Get embeddings model."""
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=os.environ.get("OPENAI_API_KEY"),
    )


def get_qdrant_client() -> QdrantClient:
    """Get Qdrant client."""
    return QdrantClient(url=QDRANT_URL)


def extract_text_with_docling(file_path: str) -> str:
    """
    Extract text from document using Docling.

    Supports: PDF, DOCX, TXT, MD
    Returns: Markdown-formatted text
    """
    try:
        from docling.document_converter import DocumentConverter

        converter = DocumentConverter()
        result = converter.convert(file_path)

        # Export to markdown
        markdown_text = result.document.export_to_markdown()

        logger.info("Docling extracted %d chars from %s", len(markdown_text), file_path)
        return markdown_text

    except ImportError:
        logger.warning("Docling not installed, falling back to basic extraction")
        return extract_text_fallback(file_path)
    except Exception as e:
        logger.warning("Docling failed: %s, using fallback", e)
        return extract_text_fallback(file_path)


def extract_text_fallback(file_path: str) -> str:
    """Fallback text extraction for simple files."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext in [".txt", ".md"]:
        with open(file_path, encoding="utf-8", errors="ignore") as f:
            return f.read()

    if ext == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
        except Exception as e:
            logger.error("PDF extraction failed: %s", e)
            return ""

    if ext == ".docx":
        try:
            from docx import Document

            doc = Document(file_path)
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            return text
        except Exception as e:
            logger.error("DOCX extraction failed: %s", e)
            return ""

    return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap
        if start >= len(text):
            break
    return chunks


async def process_and_index_document(
    file_id: str,
    file_path: str,
    user_id: str,
    filename: str,
) -> int:
    """
    Process document and index to Qdrant.

    Returns: Number of chunks indexed
    """
    # 1. Extract text
    logger.info("Extracting text from: %s", filename)
    text = extract_text_with_docling(file_path)

    if not text:
        raise ValueError(f"No text extracted from {filename}")

    # 2. Chunk text
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError(f"No chunks created from {filename}")

    logger.info("Created %d chunks from %s", len(chunks), filename)

    # 3. Index to Qdrant
    collection_name = get_collection_name(user_id)
    embeddings = get_embeddings()

    # Create Document objects with metadata
    documents = [
        Document(
            page_content=chunk,
            metadata={
                "file_id": file_id,
                "user_id": user_id,
                "filename": filename,
                "chunk_index": i,
            },
        )
        for i, chunk in enumerate(chunks)
    ]

    # Add to vector store
    QdrantVectorStore.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=collection_name,
        url=QDRANT_URL,
    )

    logger.info("Indexed %d chunks to collection %s", len(chunks), collection_name)
    return len(chunks)


async def delete_document_from_index(file_id: str, user_id: str) -> bool:
    """Remove document chunks from Qdrant."""
    collection_name = get_collection_name(user_id)
    client = get_qdrant_client()

    try:
        if not client.collection_exists(collection_name):
            return True

        # Delete points with matching file_id
        client.delete(
            collection_name=collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="metadata.file_id",
                        match=MatchValue(value=file_id),
                    )
                ]
            ),
        )

        logger.info("Removed file %s from index", file_id)
        return True

    except Exception as e:
        logger.error("Failed to delete from index: %s", e)
        return False


async def search_user_documents(
    user_id: str,
    query: str,
    top_k: int = 5,
    file_ids: list[str] = None,
) -> list[dict]:
    """
    Search user's documents in Qdrant.

    Args:
        user_id: User ID
        query: Search query
        top_k: Number of results
        file_ids: Optional list of specific file IDs to search

    Returns: List of search results with score, text, metadata
    """
    collection_name = get_collection_name(user_id)
    embeddings = get_embeddings()
    client = get_qdrant_client()

    if not client.collection_exists(collection_name):
        return []

    vectorstore = QdrantVectorStore.from_existing_collection(
        collection_name=collection_name,
        embedding=embeddings,
        url=QDRANT_URL,
    )

    # TODO: Add filter for specific file_ids if needed
    # if file_ids:
    #     filter = Filter(must=[...])

    results = vectorstore.similarity_search_with_score(query, k=top_k)

    return [
        {
            "score": float(score),
            "text": doc.page_content,
            "file_id": doc.metadata.get("file_id"),
            "filename": doc.metadata.get("filename"),
            "chunk_index": doc.metadata.get("chunk_index"),
        }
        for doc, score in results
    ]
