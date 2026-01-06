from typing import List
from datetime import datetime, timezone
import structlog
from app.db.vector import get_vector_store, nodes_from_chunks, delete_doc_nodes, upsert_nodes

log = structlog.get_logger()


def reindex_doc(doc_id: str, chunks: List[dict]) -> int:
	vs = get_vector_store()
	delete_doc_nodes(vs, doc_id)
	nodes = nodes_from_chunks(chunks)
	if not nodes:
		return 0
	upsert_nodes(nodes)
	log.info("doc_reindexed", doc_id=doc_id, chunks=len(nodes))
	return len(nodes)


