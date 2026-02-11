"""Global error handler middleware.

Converts application exceptions to appropriate HTTP responses.
"""

from fastapi import Request
from fastapi.responses import JSONResponse

from backend.core.exceptions import (
    AppError,
    MaxParticlesExceededError,
    NotFoundError,
    SimulationError,
    ValidationError,
)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle application-level errors.

    Args:
        request: The incoming request.
        exc: The application error.

    Returns:
        A JSON error response with appropriate status code.
    """
    if isinstance(exc, NotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
    if isinstance(exc, MaxParticlesExceededError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})
    if isinstance(exc, ValidationError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})
    if isinstance(exc, SimulationError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": str(exc)})
