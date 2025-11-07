from fastapi import HTTPException, status
from typing import Optional, List, Dict, Any


class BaseHTTPException(HTTPException):
    """Base class for custom HTTP exceptions."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.details = details
        # FastAPI's HTTPException uses 'detail' for the main message passed to the response.
        # We'll construct a structured error for our ErrorResponse schema.
        # The actual response formatting will be handled by an exception handler.
        super().__init__(status_code=status_code, detail=message, headers=headers)


class HTTPNotFoundError(BaseHTTPException):
    def __init__(
        self,
        message: str = "Resource not found.",
        error_code: str = "NOT_FOUND",
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            status.HTTP_404_NOT_FOUND, error_code, message, details, headers
        )


class HTTPBadRequestError(BaseHTTPException):
    def __init__(
        self,
        message: str = "Bad request.",
        error_code: str = "BAD_REQUEST",
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            status.HTTP_400_BAD_REQUEST, error_code, message, details, headers
        )


class HTTPForbiddenError(BaseHTTPException):
    def __init__(
        self,
        message: str = "Access forbidden.",
        error_code: str = "FORBIDDEN",
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            status.HTTP_403_FORBIDDEN, error_code, message, details, headers
        )


class HTTPUnauthorizedError(BaseHTTPException):
    # Note: FastAPI's Depends(oauth2_scheme) typically raises a 401 with WWW-Authenticate header.
    # This custom one can be used for other specific unauthorized scenarios if needed.
    def __init__(
        self,
        message: str = "Unauthorized access.",
        error_code: str = "UNAUTHORIZED",
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = {
            "WWW-Authenticate": "Bearer"
        },  # Default for 401
    ):
        super().__init__(
            status.HTTP_401_UNAUTHORIZED, error_code, message, details, headers
        )


# Business logic exceptions (not HTTP exceptions) - removed duplicates below


class HTTPConflictError(BaseHTTPException):
    def __init__(
        self,
        message: str = "Conflict with current state of the resource.",
        error_code: str = "CONFLICT",
        details: Optional[List[Dict[str, Any]]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            status.HTTP_409_CONFLICT, error_code, message, details, headers
        )


class HTTPUnprocessableEntityError(BaseHTTPException):
    # Typically used for validation errors, FastAPI handles this automatically for Pydantic models.
    # This custom one could be for business logic validation failures.
    def __init__(
        self,
        message: str = "Unprocessable entity.",
        error_code: str = "UNPROCESSABLE_ENTITY",  # Or "VALIDATION_ERROR" if preferred
        details: Optional[
            List[Dict[str, Any]]
        ] = None,  # Often Pydantic validation details
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            status.HTTP_422_UNPROCESSABLE_ENTITY, error_code, message, details, headers
        )


# Simple exception classes for service layer
class NotFoundError(Exception):
    """Raised when a resource is not found."""
    pass


class ForbiddenError(Exception):
    """Raised when access is forbidden."""
    pass


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class ConflictError(Exception):
    """Raised when there's a conflict with existing resources."""
    pass


# It would be beneficial to add a global exception handler in main.py or a middleware
# to catch these custom exceptions and format them into the ErrorResponse schema.
# For example:
# from fastapi import Request
# from fastapi.responses import JSONResponse
# from src.schemas.base import ErrorResponse, ErrorDetail
#
# async def custom_http_exception_handler(request: Request, exc: BaseHTTPException):
#     return JSONResponse(
#         status_code=exc.status_code,
#         content=ErrorResponse(
#             error=ErrorDetail(
#                 code=exc.error_code,
#                 message=exc.message, # or exc.detail from FastAPI's HTTPException
#                 details=exc.details
#             )
#         ).model_dump(exclude_none=True) # Pydantic v2
#     )
#
# And then in main.py:
# app.add_exception_handler(BaseHTTPException, custom_http_exception_handler)
