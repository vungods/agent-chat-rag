"""Files REST API endpoints."""

import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel

from ..auth.deps import CurrentUser, get_current_user
from . import service

router = APIRouter(prefix="/files", tags=["files"])
logger = logging.getLogger(__name__)


# ============ Response Models ============


class FileResponse(BaseModel):
    """File metadata response."""

    id: str
    user_id: str
    filename: str
    content_type: str
    size_bytes: int
    status: str
    chunk_count: int
    error_message: str | None
    created_at: str


class FileListResponse(BaseModel):
    """List of files response."""

    files: list[FileResponse]
    total: int


# ============ Endpoints ============


@router.post("", response_model=FileResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Upload a document for the current user.

    Supported formats: PDF, TXT, DOCX, MD
    Max size: 50MB
    """
    # Validate file type
    allowed_types = [
        "application/pdf",
        "text/plain",
        "text/markdown",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ]
    allowed_extensions = [".pdf", ".txt", ".md", ".docx"]

    filename = file.filename or "unknown"
    ext = "." + filename.split(".")[-1].lower() if "." in filename else ""

    if file.content_type not in allowed_types and ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {file.content_type}",
        )

    # Read file content
    content = await file.read()

    # Check size (50MB max)
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size is 50MB.",
        )

    logger.info(f"Uploading file: {filename} ({len(content)} bytes) for user {current_user.id}")

    # Upload and process
    file_doc = await service.upload_file(
        user_id=current_user.id,
        filename=filename,
        content_type=file.content_type or "application/octet-stream",
        content=content,
    )

    return FileResponse(
        id=file_doc["id"],
        user_id=file_doc["user_id"],
        filename=file_doc["filename"],
        content_type=file_doc["content_type"],
        size_bytes=file_doc["size_bytes"],
        status=file_doc["status"],
        chunk_count=file_doc.get("chunk_count", 0),
        error_message=file_doc.get("error_message"),
        created_at=file_doc["created_at"].isoformat(),
    )


@router.get("", response_model=FileListResponse)
async def list_files(
    current_user: CurrentUser = Depends(get_current_user),
    limit: int = 50,
    skip: int = 0,
):
    """List all files for the current user."""
    files = await service.list_files(user_id=current_user.id, limit=limit, skip=skip)

    return FileListResponse(
        files=[
            FileResponse(
                id=f["id"],
                user_id=f["user_id"],
                filename=f["filename"],
                content_type=f["content_type"],
                size_bytes=f["size_bytes"],
                status=f["status"],
                chunk_count=f.get("chunk_count", 0),
                error_message=f.get("error_message"),
                created_at=f["created_at"].isoformat(),
            )
            for f in files
        ],
        total=len(files),
    )


@router.get("/{file_id}", response_model=FileResponse)
async def get_file(
    file_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Get file details."""
    file_doc = await service.get_file(file_id=file_id, user_id=current_user.id)

    if not file_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    return FileResponse(
        id=file_doc["id"],
        user_id=file_doc["user_id"],
        filename=file_doc["filename"],
        content_type=file_doc["content_type"],
        size_bytes=file_doc["size_bytes"],
        status=file_doc["status"],
        chunk_count=file_doc.get("chunk_count", 0),
        error_message=file_doc.get("error_message"),
        created_at=file_doc["created_at"].isoformat(),
    )


@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Soft delete a file."""
    success = await service.delete_file(file_id=file_id, user_id=current_user.id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    return {"status": "deleted", "file_id": file_id}
