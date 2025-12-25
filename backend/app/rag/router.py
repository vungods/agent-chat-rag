"""RAG API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from . import service

router = APIRouter(prefix="/rag", tags=["rag"])


# ============ Request/Response Models ============


class IndexRequest(BaseModel):
    """Request to index content."""

    collection: str = "documents"
    content: str
    metadata: dict | None = None


class IndexResponse(BaseModel):
    """Response after indexing."""

    indexed: int
    collection: str
    start_id: int
    end_id: int


class SearchRequest(BaseModel):
    """Request to search."""

    collection: str = "documents"
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    """Single search result."""

    id: int
    score: float
    text: str
    metadata: dict


class SearchResponse(BaseModel):
    """Response with search results."""

    results: list[SearchResult]
    query: str
    collection: str


# ============ Endpoints ============


@router.post("/index", response_model=IndexResponse)
async def index_content(request: IndexRequest):
    """Index content into a collection."""
    result = service.index_document(
        collection=request.collection,
        content=request.content,
        metadata=request.metadata,
    )
    return IndexResponse(**result)


@router.post("/search", response_model=SearchResponse)
async def search_content(request: SearchRequest):
    """Search for relevant content."""
    results = service.search_documents(
        collection=request.collection,
        query=request.query,
        top_k=request.top_k,
    )
    return SearchResponse(
        results=[SearchResult(**r) for r in results],
        query=request.query,
        collection=request.collection,
    )


@router.get("/collections")
async def list_all_collections():
    """List all collections."""
    collections = service.list_collections()
    return {"collections": collections}


@router.delete("/collections/{name}")
async def delete_col(name: str):
    """Delete a collection."""
    deleted = service.delete_collection(name)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Collection '{name}' not found")
    return {"deleted": name}
