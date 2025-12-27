"""Authentication module."""

from .deps import get_current_user
from .router import router
from .service import create_access_token, verify_password

__all__ = ["router", "get_current_user", "create_access_token", "verify_password"]
