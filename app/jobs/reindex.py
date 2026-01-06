from typing import Dict
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.models import Document, Chunk
from sqlalchemy import select
from app.rag.index import reindex_doc
import structlog

log = structlog.get_logger()


def reindex_all() -> Dict[str, int]:
	stats = {"docs": 0, "embeddings": 0}
	with SessionLocal() as session:
		docs = list(session.scalars(select(Document)))
		for doc in docs:
			chunks = list(session.scalars(select(Chunk).where(Chunk.doc_id == doc.doc_id)))
			chunk_dicts = [
				{
					"chunk_id": c.chunk_id,
					"doc_id": c.doc_id,
					"title": c.title,
					"url": c.url,
					"heading_path": c.heading_path,
					"text": c.text,
					"updated_at": c.updated_at,
				}
				for c in chunks
			]
			stats["embeddings"] += reindex_doc(doc.doc_id, chunk_dicts)
			stats["docs"] += 1
	return stats


