"""Authentication API endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr

from ..db import get_db
from ..db.models import generate_id, not_deleted_filter
from .deps import CurrentUser, get_current_user
from .service import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


# ============ Request/Response Models ============


class RegisterRequest(BaseModel):
    """User registration request."""

    email: EmailStr
    password: str
    name: str = ""


class LoginRequest(BaseModel):
    """User login request."""

    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Authentication response with token."""

    access_token: str
    token_type: str = "bearer"
    user: dict


class UserResponse(BaseModel):
    """User info response."""

    id: str
    email: str
    name: str
    role: str


# ============ Endpoints ============


@router.post("/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    """Register a new user."""
    db = get_db()

    # Check if email exists
    existing = await db.users.find_one({"email": request.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    # Create user
    user = {
        "id": generate_id(),
        "email": request.email,
        "password_hash": hash_password(request.password),
        "name": request.name or request.email.split("@")[0],
        "role": "user",
        "created_at": datetime.utcnow(),
        "is_deleted": False,
        "deleted_at": None,
    }

    await db.users.insert_one(user)

    # Generate token
    token = create_access_token(
        {"user_id": user["id"], "email": user["email"], "role": user["role"]}
    )

    return AuthResponse(
        access_token=token,
        user={"id": user["id"], "email": user["email"], "name": user["name"], "role": user["role"]},
    )


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    """Login and get access token."""
    db = get_db()

    # Find user
    user = await db.users.find_one({"email": request.email, **not_deleted_filter()})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    # Generate token
    token = create_access_token(
        {"user_id": user["id"], "email": user["email"], "role": user["role"]}
    )

    return AuthResponse(
        access_token=token,
        user={
            "id": user["id"],
            "email": user["email"],
            "name": user.get("name", ""),
            "role": user.get("role", "user"),
        },
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser = Depends(get_current_user)):
    """Get current user info."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
    )
