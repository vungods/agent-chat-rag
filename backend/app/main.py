"""
AI Chat Agent - FastAPI Backend

Main application entry point.
Follows modular initialization guidelines - conditional module loading.
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import config
from .db import close_db, connect_db
from .errors import AppError

# Configure logging from env
log_level = os.environ.get("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level), format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Suppress noisy third-party loggers
logging.getLogger("pymongo").setLevel(logging.WARNING)
logging.getLogger("pymongo.topology").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting up...")
    logger.info(f"Enabled modules: {config.list_modules()}")

    # Initialize tracing (LangSmith)
    from .core.tracing import init_tracing

    init_tracing()

    # Initialize search module
    from .search import init_search

    init_search()

    await connect_db()
    logger.info("Database connected")

    yield

    # Shutdown
    logger.info("Shutting down...")
    await close_db()
    logger.info("Database disconnected")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app_name = os.environ.get("APP_NAME", "AI Chat Agent")
    debug = os.environ.get("DEBUG", "false").lower() == "true"

    app = FastAPI(
        title=app_name,
        description="AI Chat Agent with multi-provider LLM support",
        version="0.1.0",
        lifespan=lifespan,
        debug=debug,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.__class__.__name__,
                "message": str(exc),
                "context": exc.context,
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error")
        return JSONResponse(
            status_code=500,
            content={
                "error": "InternalError",
                "message": "An unexpected error occurred",
            },
        )

    # ========== Conditional Module Loading ==========
    # Auth is always loaded
    from .auth import router as auth_router

    app.include_router(auth_router, prefix="/api")
    logger.info("Loaded module: auth")

    if config.is_module_enabled("sessions"):
        from .sessions import router as sessions_router

        app.include_router(sessions_router, prefix="/api")
        logger.info("Loaded module: sessions")

        # Files module depends on sessions (same db)
        from .files import router as files_router

        app.include_router(files_router, prefix="/api")
        logger.info("Loaded module: files")

    if config.is_module_enabled("chat"):
        from .chat import router as chat_router

        app.include_router(chat_router, prefix="/api")
        logger.info("Loaded module: chat")

    from .models import router as models_router

    app.include_router(models_router)

    if config.is_module_enabled("rag"):
        try:
            from .rag import router as rag_router

            app.include_router(rag_router, prefix="/api")
            logger.info("Loaded module: rag")
        except ImportError:
            logger.warning("RAG module enabled but not implemented yet")

    if config.is_module_enabled("storage"):
        try:
            from .storage import router as storage_router

            app.include_router(storage_router, prefix="/api")
            logger.info("Loaded module: storage")
        except ImportError:
            logger.warning("Storage module enabled but not implemented yet")

    # Health check
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "modules": config.list_modules(),
        }

    @app.get("/api/config/modules")
    async def list_enabled_modules():
        """List enabled modules."""
        return {"modules": config.list_modules()}

    return app


app = create_app()
