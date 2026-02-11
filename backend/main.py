"""FastAPI application entry point.

Initializes the application with middleware, routers, and event handlers.
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.middleware.error_handler import app_error_handler
from backend.api.router import router
from backend.api.v1.websocket.simulation_ws import ws_router
from backend.config import settings
from backend.core.exceptions import AppError


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup/shutdown."""
    # Startup: nothing to initialize beyond what SQLAlchemy handles lazily
    yield
    # Shutdown: dispose database engine
    from backend.db.session import engine
    await engine.dispose()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        The configured FastAPI application instance.
    """
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]

    # Routers
    app.include_router(router, prefix=settings.api_v1_prefix)
    app.include_router(ws_router)

    return app


app = create_app()
