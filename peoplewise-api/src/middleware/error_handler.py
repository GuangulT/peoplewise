from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from typing import Callable, Awaitable
import structlog

from src.schemas.base import ErrorResponse, ErrorDetail
from src.core.exceptions import BaseHTTPException as CustomBaseHTTPException

logger = structlog.get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            return await self.handle_exception(request, exc)

    async def handle_exception(self, request: Request, exc: Exception) -> JSONResponse:
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        error_code = "INTERNAL_SERVER_ERROR"
        message = "An unexpected internal server error occurred."
        details = None

        if isinstance(exc, CustomBaseHTTPException):
            status_code = exc.status_code
            error_code = exc.error_code
            message = exc.message  # exc.message is what we defined
            details = exc.details
            logger.warning(
                "custom_http_exception_caught",
                error_code=error_code,
                message=message,
                status_code=status_code,
                details=details,
                path=str(request.url.path),
                method=request.method,
                # exc_info=True # Potentially too verbose for handled custom exceptions unless debugging
            )
        elif isinstance(exc, FastAPIHTTPException):
            status_code = exc.status_code
            message = str(exc.detail)  # FastAPI's HTTPException uses 'detail'
            error_code = (
                "HTTP_EXCEPTION"  # Generic code for standard FastAPI exceptions
            )
            # details might be part of exc.detail if it's a RequestValidationError
            # For a simple HTTPException, details are usually not structured this way.
            if hasattr(exc, "errors") and callable(
                exc.errors
            ):  # For RequestValidationError
                error_code = "VALIDATION_ERROR"
                try:
                    details = exc.errors()
                except (
                    Exception
                ):  # Pydantic's errors() can sometimes fail if not a validation error.
                    details = [
                        {"loc": [], "msg": message, "type": "unknown_validation_error"}
                    ]

            else:
                details = [{"message": message}]

            logger.warning(
                "fastapi_http_exception_caught",
                error_code=error_code,
                message=message,
                status_code=status_code,
                details=details,
                path=str(request.url.path),
                method=request.method,
            )
        else:  # Unhandled Python exception
            logger.error(
                "unhandled_exception_caught",
                message=str(exc),
                path=str(request.url.path),
                method=request.method,
                exc_info=True,  # Include full stack trace for unhandled errors
            )
            # For security, don't expose raw exception message to client in prod for generic Exception
            message = "An unexpected internal server error occurred."
            error_code = "INTERNAL_SERVER_ERROR"
            details = None

        error_detail_obj = ErrorDetail(
            code=error_code, message=message, details=details
        )
        error_response_obj = ErrorResponse(error=error_detail_obj)

        return JSONResponse(
            status_code=status_code,
            content=error_response_obj.model_dump(exclude_none=True),  # Pydantic v2
        )
