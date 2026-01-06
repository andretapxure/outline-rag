from typing import List, Optional, Any, Dict
from pydantic import BaseModel


class SyncRequest(BaseModel):
	full: bool = False


class SyncResponse(BaseModel):
	docs_processados: int
	chunks_processados: int
	embeddings_atualizados: int
	duration_ms: int


class QueryRequest(BaseModel):
	question: str
	debug: bool = False


class Citation(BaseModel):
	idx: int
	title: str
	url: Optional[str]
	doc_id: Optional[str]
	chunk_id: Optional[str]
	heading_path: Optional[str]


class QueryDebugEntry(BaseModel):
	chunk_id: str
	score: float
	rerank_score: Optional[float] = None
	metadata: Dict[str, Any]


class QueryResponse(BaseModel):
	answer: str
	citations: List[Citation]
	debug: Optional[Dict[str, List[QueryDebugEntry]]] = None


