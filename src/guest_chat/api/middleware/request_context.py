from time import perf_counter
from uuid import uuid4

import structlog
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

logger = structlog.get_logger(__name__)


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach request-specific context to application logs."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = str(uuid4())
        start_time = perf_counter()

        structlog.contextvars.clear_contextvars()

        structlog.contextvars.bind_contextvars(
            request_id=request_id,
        )

        try:
            response = await call_next(request)

            duration_ms = round(
                (perf_counter() - start_time) * 1000,
                2,
            )

            response.headers["X-Request-ID"] = request_id

            logger.info(
                "http.request.completed",
                method=request.method,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )

            return response

        except Exception as exc:
            logger.error(
                "http.request.failed",
                error_type=type(exc).__name__,
                duration_ms=round(
                    (perf_counter() - start_time) * 1000,
                    2,
                ),
            )

            raise

        finally:
            structlog.contextvars.clear_contextvars()
