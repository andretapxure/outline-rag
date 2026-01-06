from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.settings import settings
from app.logging import configure_logging, RequestIdMiddleware
from app.api.routes_health import router as health_router
from app.api.routes_sync import router as sync_router
from app.api.routes_query import router as query_router


configure_logging(settings.log_level)
log = structlog.get_logger()

app = FastAPI(title=settings.app_name)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.allowed_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(health_router, prefix="")
app.include_router(sync_router, prefix="")
app.include_router(query_router, prefix="")


