# src/middleware/request_logging.py
from __future__ import annotations

import os
import time
import uuid
import json
import structlog
from typing import Any, Dict

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Match

logger = structlog.get_logger(__name__)

SAFE_BODY_LIMIT = int(os.getenv("REQLOG_SAFE_BODY_LIMIT", "2048"))  # bytes
LOG_REQUEST_BODY = os.getenv("REQLOG_LOG_BODY", "true").lower() in {"1", "true", "yes"}
REDACT_KEYS = {"password", "pass", "pwd", "secret", "token", "access_token", "refresh_token", "authorization"}

TEXTUAL_CT_PREFIXES = ("text/",)
JSON_CT = "application/json"
FORM_CT = "application/x-www-form-urlencoded"
MULTIPART_CT = "multipart/form-data"


def _should_log_body(req: Request) -> bool:
    if not LOG_REQUEST_BODY:
        return False
    if req.method not in {"POST", "PUT", "PATCH"}:
        return False
    ct = (req.headers.get("content-type") or "").lower()
    if not ct:
        return False
    # Skip large/binary-like bodies such as multipart uploads
    if ct.startswith(MULTIPART_CT):
        return False
    # Allow JSON and plain text-ish content types
    if ct.startswith(JSON_CT) or ct.startswith(TEXTUAL_CT_PREFIXES) or ct.startswith(FORM_CT):
        return True
    return False


def _redact_json(obj: Any) -> Any:
    """Recursively redact sensitive keys from parsed JSON."""
    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for k, v in obj.items():
            if k.lower() in REDACT_KEYS:
                out[k] = "***redacted***"
            else:
                out[k] = _redact_json(v)
        return out
    if isinstance(obj, list):
        return [_redact_json(x) for x in obj]
    return obj


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        started = time.time()

        # correlation id
        cid = request.headers.get("X-Correlation-Id") or str(uuid.uuid4())
        request.state.correlation_id = cid  # let deps/handlers reuse it

        # route name (best-effort)
        route_name = "unknown_route"
        for route in request.app.routes:
            try:
                match, _ = route.matches(request.scope)
                if match == Match.FULL:
                    route_name = getattr(route, "name", None) or getattr(route, "path", "unknown_route")
                    break
            except Exception:
                pass

        # client info
        client_host = request.client.host if request.client else "unknown"
        client_port = request.client.port if request.client else "unknown"

        # Optional: read+replay request body safely
        body_preview = None
        if _should_log_body(request):
            try:
                raw = await request.body()  # consumes the stream
                # Re-inject the body so downstream can read it again
                async def receive() -> dict:
                    return {"type": "http.request", "body": raw, "more_body": False}
                request._receive = receive  # starlette contract; safe for our use-case

                if raw and len(raw) <= SAFE_BODY_LIMIT:
                    ct = (request.headers.get("content-type") or "").lower()
                    if ct.startswith(JSON_CT):
                        try:
                            parsed = json.loads(raw.decode("utf-8", errors="replace"))
                            redacted = _redact_json(parsed)
                            body_preview = json.dumps(redacted, ensure_ascii=False)
                        except Exception:
                            body_preview = raw.decode("utf-8", errors="replace")
                    else:
                        body_preview = raw.decode("utf-8", errors="replace")
                else:
                    body_preview = f"[{len(raw)} bytes]"
            except Exception:
                body_preview = "[unreadable]"

        logger.info(
            "request_started",
            correlation_id=cid,
            http_method=request.method,
            http_path=str(request.url.path),
            http_query=str(request.query_params),
            client_ip=f"{client_host}:{client_port}",
            route=route_name,
            body_preview=body_preview,
        )

        try:
            response: Response = await call_next(request)

            # Add correlation to response so clients can echo it back
            response.headers["X-Correlation-Id"] = cid

            dur_ms = round((time.time() - started) * 1000, 2)
            # Optional response size if available
            resp_len = response.headers.get("content-length")

            logger.info(
                "request_finished",
                correlation_id=cid,
                http_method=request.method,
                http_path=str(request.url.path),
                http_status_code=response.status_code,
                duration_ms=dur_ms,
                route=route_name,
                response_length=resp_len,
            )
            return response

        except Exception:
            dur_ms = round((time.time() - started) * 1000, 2)
            logger.exception(
                "request_failed_unhandled",
                correlation_id=cid,
                http_method=request.method,
                http_path=str(request.url.path),
                duration_ms=dur_ms,
                route=route_name,
            )
            # Let global exception handlers produce the actual response
            raise
