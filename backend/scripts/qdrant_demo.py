"""
Qdrant Demo Script
Demonstrates basic Qdrant operations: create collection, add vectors, search

Usage:
    python scripts/qdrant_demo.py
"""

import os

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

# Connect to Qdrant
QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")
client = QdrantClient(url=QDRANT_URL)

COLLECTION_NAME = "demo_documents"
VECTOR_SIZE = 4  # Small for demo, real embeddings are 1536 (OpenAI)


def create_collection():
    """Create a collection to store vectors."""
    # Delete if exists (for demo purposes)
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
    print(f"✅ Created collection: {COLLECTION_NAME}")


def add_mock_data():
    """Add mock documents with fake embeddings."""
    # In real app, you'd use OpenAI embeddings
    # Here we use simple fake vectors for demo
    documents = [
        {"id": 1, "text": "Python là ngôn ngữ lập trình phổ biến", "vector": [0.1, 0.2, 0.3, 0.4]},
        {"id": 2, "text": "FastAPI là framework web nhanh", "vector": [0.2, 0.3, 0.4, 0.5]},
        {"id": 3, "text": "Docker giúp đóng gói ứng dụng", "vector": [0.3, 0.4, 0.5, 0.6]},
        {"id": 4, "text": "MongoDB là NoSQL database", "vector": [0.4, 0.5, 0.6, 0.7]},
        {"id": 5, "text": "Qdrant lưu trữ vector embeddings", "vector": [0.5, 0.6, 0.7, 0.8]},
    ]

    points = [
        PointStruct(
            id=doc["id"],
            vector=doc["vector"],
            payload={"text": doc["text"]},  # Metadata
        )
        for doc in documents
    ]

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"✅ Added {len(points)} documents to collection")


def search_similar(query_vector: list[float], top_k: int = 3):
    """Search for similar documents."""
    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k,
    )

    print(f"\n🔍 Search results (top {top_k}):")
    for i, result in enumerate(results, 1):
        print(f"  {i}. Score: {result.score:.4f} | Text: {result.payload['text']}")

    return results


def main():
    print("=" * 50)
    print("Qdrant Demo")
    print("=" * 50)

    # 1. Create collection
    create_collection()

    # 2. Add mock data
    add_mock_data()

    # 3. Search for similar documents
    # Query: Similar to "Python programming" (fake vector)
    query_vector = [0.15, 0.25, 0.35, 0.45]
    search_similar(query_vector)

    # Another query: Similar to "database" topics
    print("\n" + "-" * 30)
    query_vector = [0.45, 0.55, 0.65, 0.75]
    search_similar(query_vector)

    print("\n✅ Demo complete! Check Qdrant dashboard: http://localhost:6333/dashboard")


if __name__ == "__main__":
    main()
