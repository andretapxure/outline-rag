from typing import List, Optional
from llama_index.core import StorageContext
from llama_index.core.schema import TextNode, NodeWithScore
from llama_index.vector_stores.postgres import PGVectorStore
from app.settings import settings
import structlog
from sqlalchemy.engine.url import make_url
from functools import lru_cache
from app.rag.embeddings import get_embedding_model

log = structlog.get_logger()


def get_vector_store() -> PGVectorStore:
	# Parse DATABASE_URL and construct PGVectorStore using connection params
	url = make_url(settings.database_url)
	host = url.host or "postgres"
	port = int(url.port or 5432)
	user = url.username or "postgres"
	password = url.password or "postgres"
	database = url.database or "outline_rag"
	return PGVectorStore.from_params(
		host=host,
		port=port,
		database=database,
		user=user,
		password=password,
		embed_dim=_get_embedding_dimension(),
	)


def nodes_from_chunks(chunks: List[dict]) -> List[TextNode]:
	nodes: List[TextNode] = []
	for ch in chunks:
		metadata = {
			"doc_id": ch["doc_id"],
			"title": ch["title"],
			"url": ch.get("url"),
			"heading_path": ch.get("heading_path"),
			"chunk_id": ch["chunk_id"],
			"updated_at": ch.get("updated_at").isoformat() if ch.get("updated_at") else None,
		}
		node = TextNode(
			id_=ch["chunk_id"],
			text=ch["text"],
			metadata={k: v for k, v in metadata.items() if v is not None},
		)
		nodes.append(node)
	return nodes


def delete_doc_nodes(vector_store: PGVectorStore, doc_id: str) -> None:
	try:
		# Delete by metadata filter if supported, else best-effort by prefix
		vector_store.delete(metadata_filters={"doc_id": doc_id})
	except Exception:
		log.warning("vector_store_delete_failed", doc_id=doc_id)


def upsert_nodes(nodes: List[TextNode]) -> None:
	vs = get_vector_store()
	# Compute embeddings explicitly to avoid "embedding not set"
	embed_model = get_embedding_model()
	embeddings = [embed_model.get_text_embedding(n.get_content()) for n in nodes]
	for n, e in zip(nodes, embeddings):
		# set embedding on node for compatibility
		n.embedding = e  # type: ignore[attr-defined]
	vs.add(nodes)
	log.info("vector_nodes_upserted", count=len(nodes))


@lru_cache(maxsize=1)
def _get_embedding_dimension() -> int:
	model = get_embedding_model()
	vec = model.get_text_embedding("dimension probe")
	return len(vec)


