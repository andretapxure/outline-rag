import structlog
import logging
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


def configure_logging(level: str = "INFO") -> None:
	logging.basicConfig(format="%(message)s", level=level)
	structlog.configure(
		wrapper_class=structlog.make_filtering_bound_logger(getattr(logging, level, logging.INFO)),
		processors=[
			structlog.processors.TimeStamper(fmt="iso"),
			structlog.processors.add_log_level,
			structlog.processors.StackInfoRenderer(),
			structlog.processors.format_exc_info,
			structlog.processors.JSONRenderer(),
		],
	)


class RequestIdMiddleware(BaseHTTPMiddleware):
	async def dispatch(self, request: Request, call_next) -> Response:
		request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
		request.state.request_id = request_id
		with structlog.contextvars.bound_contextvars(request_id=request_id, path=str(request.url.path)):
			response = await call_next(request)
			response.headers["x-request-id"] = request_id
			return response


