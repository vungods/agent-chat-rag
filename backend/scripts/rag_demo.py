"""
RAG Demo with Real Embeddings
Demonstrates: chunk text → embed → store in Qdrant → search → answer with LLM

Usage:
    # 1. Index the document
    python scripts/rag_demo.py index

    # 2. Ask questions
    python scripts/rag_demo.py ask "What is stratified sampling?"
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

# Load environment variables
env_file = Path(__file__).parent.parent / "chatbot_local.env"
load_dotenv(env_file)

# Config
QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = "statistics_book"
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM = 1536
CHUNK_SIZE = 500  # characters per chunk
CHUNK_OVERLAP = 50

# Clients
qdrant = QdrantClient(url=QDRANT_URL)
openai_client = OpenAI()  # Uses OPENAI_API_KEY env var


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():  # Skip empty chunks
            chunks.append(chunk.strip())
        start = end - overlap
    return chunks


def get_embedding(text: str) -> list[float]:
    """Get embedding from OpenAI."""
    response = openai_client.embeddings.create(model=EMBEDDING_MODEL, input=text)
    return response.data[0].embedding


def index_document(file_path: str):
    """Index a document into Qdrant."""
    print(f"📄 Reading: {file_path}")
    with open(file_path, encoding="utf-8") as f:
        content = f.read()

    # Create collection
    if qdrant.collection_exists(COLLECTION_NAME):
        qdrant.delete_collection(COLLECTION_NAME)

    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
    )
    print(f"✅ Created collection: {COLLECTION_NAME}")

    # Chunk text
    chunks = chunk_text(content)
    print(f"📝 Created {len(chunks)} chunks")

    # Embed and store (batch for efficiency)
    points = []
    for i, chunk in enumerate(chunks):
        if i % 20 == 0:
            print(f"   Embedding chunk {i + 1}/{len(chunks)}...")

        embedding = get_embedding(chunk)
        points.append(PointStruct(id=i, vector=embedding, payload={"text": chunk, "chunk_id": i}))

    # Upsert in batches
    batch_size = 100
    for i in range(0, len(points), batch_size):
        batch = points[i : i + batch_size]
        qdrant.upsert(collection_name=COLLECTION_NAME, points=batch)

    print(f"✅ Indexed {len(points)} chunks into Qdrant")
    print("🔍 Dashboard: http://localhost:6333/dashboard")


def search_similar(query: str, top_k: int = 5) -> list[str]:
    """Search for similar chunks."""
    query_embedding = get_embedding(query)

    results = qdrant.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_embedding,
        limit=top_k,
    )

    return [r.payload["text"] for r in results]


def answer_question(question: str):
    """Answer a question using RAG."""
    print(f"\n❓ Question: {question}\n")

    # 1. Search for relevant chunks
    print("🔍 Searching for relevant context...")
    relevant_chunks = search_similar(question, top_k=3)

    # 2. Build context
    context = "\n\n---\n\n".join(relevant_chunks)

    print("📚 Context found:")
    for i, chunk in enumerate(relevant_chunks, 1):
        preview = chunk[:100].replace("\n", " ") + "..."
        print(f"   {i}. {preview}")

    # 3. Ask LLM with context
    print("\n💬 Generating answer...")
    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful statistics tutor. Answer questions based on the provided context. If the context doesn't contain the answer, say so.",
            },
            {"role": "user", "content": f"Context:\n{context}\n\n---\n\nQuestion: {question}"},
        ],
        temperature=0.7,
    )

    answer = response.choices[0].message.content
    print(f"\n✅ Answer:\n{answer}")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scripts/rag_demo.py index           # Index the document")
        print("  python scripts/rag_demo.py ask <question>  # Ask a question")
        return

    command = sys.argv[1]

    if command == "index":
        # Find content.md in same directory
        script_dir = Path(__file__).parent
        file_path = script_dir / "content.md"
        index_document(str(file_path))

    elif command == "ask":
        if len(sys.argv) < 3:
            print("Usage: python scripts/rag_demo.py ask <question>")
            return
        question = " ".join(sys.argv[2:])
        answer_question(question)

    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
