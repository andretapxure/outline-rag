from time import perf_counter
from fastapi import APIRouter
import structlog
from app.api.schemas import SyncRequest, SyncResponse
from app.jobs.sync_outline import run_sync

router = APIRouter()
log = structlog.get_logger()


@router.post("/sync", response_model=SyncResponse)
def sync_endpoint(req: SyncRequest) -> SyncResponse:
	start = perf_counter()
	stats = run_sync(full=req.full)
	elapsed = int((perf_counter() - start) * 1000)
	log.info("sync_done", stats=stats, duration_ms=elapsed)
	return SyncResponse(
		docs_processados=stats["docs"],
		chunks_processados=stats["chunks"],
		embeddings_atualizados=stats["embeddings"],
		duration_ms=elapsed,
	)


