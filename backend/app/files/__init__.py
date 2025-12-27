"""Files module for document management."""

from .router import router
from .service import delete_file, get_file, list_files, upload_file

__all__ = ["router", "upload_file", "list_files", "get_file", "delete_file"]
