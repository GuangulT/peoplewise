import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from typing import Optional, Callable, Awaitable

# Import the context variable from logging_config
# Ensure logging_config.py is structured to allow this import (e.g., not calling configure_logging at module level)
try:
    from src.core.logging_config import correlation_id_var
except ImportError:
    # Fallback or error if logging_config is not found or correlation_id_var is not defined
    # This can happen if the file structure is not as expected or due to circular dependencies.
    # For this setup, we assume direct import is fine.
    # A more robust way might be to have correlation_id_var in a more central, simpler module.
    import contextvars

    correlation_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
        "correlation_id", default=None
    )


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Try to get correlation_id from header
        correlation_id = request.headers.get("X-Correlation-ID")

        if not correlation_id:
            correlation_id = str(uuid.uuid4())

        # Store it in contextvar
        token = correlation_id_var.set(correlation_id)

        # Process the request
        response = await call_next(request)

        # Add X-Correlation-ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id

        # Reset contextvar (important for cleanup)
        correlation_id_var.reset(token)

        return response
