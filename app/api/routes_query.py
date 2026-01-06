from fastapi import APIRouter
from typing import Dict, Any, List
import structlog
from app.api.schemas import QueryRequest, QueryResponse, Citation, QueryDebugEntry
from app.rag.retriever import retrieve_top_k
from app.rag.rerank import rerank
from app.rag.qa import build_answer_pt

router = APIRouter()
log = structlog.get_logger()


@router.post("/query", response_model=QueryResponse)
def query_endpoint(req: QueryRequest) -> QueryResponse:
	retrieved = retrieve_top_k(req.question, top_k=30)
	reranked = rerank(req.question, retrieved, top_n=8)
	result = build_answer_pt(req.question, reranked)

	citations = [Citation(**c) for c in result["citations"]]
	debug = None
	if req.debug:
		debug = {
			"retrieved_top": [
				QueryDebugEntry(
					chunk_id=r["chunk_id"],
					score=r["score"],
					metadata=r["metadata"],
				)
				for r in retrieved[:30]
			],
			"reranked_top": [
				QueryDebugEntry(
					chunk_id=r["chunk_id"],
					score=r["score"],
					rerank_score=r.get("rerank_score"),
					metadata=r["metadata"],
				)
				for r in reranked[:8]
			],
		}

	return QueryResponse(answer=result["answer"], citations=citations, debug=debug)


