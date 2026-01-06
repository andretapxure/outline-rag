from typing import Dict, List
from datetime import datetime, timezone
import structlog
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.session import SessionLocal
from app.db import crud
from app.outline.client import OutlineClient
from app.outline.extractor import iter_all_documents, fetch_document_markdown
from app.outline.normalizer import normalize_markdown
from app.rag.chunking import chunk_markdown
from app.rag.index import reindex_doc
from app.settings import settings

log = structlog.get_logger()


def run_sync(full: bool = False) -> Dict[str, int]:
	stats = {"docs": 0, "chunks": 0, "embeddings": 0}
	client = OutlineClient(settings.outline_base_url, settings.outline_api_key)
	if not client.probe_auth():
		raise RuntimeError("Outline credentials invalid")

	with SessionLocal() as session:
		state = crud.get_sync_state(session)
		last_synced_at = state.last_synced_at if not full else None
		log.info("sync_start", full=full, last_synced_at=str(last_synced_at))

		for doc in iter_all_documents(client):
			doc_id = doc.get("id")
			title = doc.get("title") or "(Sem título)"
			url = doc.get("url")
			updated_at_str = doc.get("updatedAt") or doc.get("updated_at")
			updated_at = None
			if updated_at_str:
				try:
					updated_at = datetime.fromisoformat(updated_at_str.replace("Z", "+00:00"))
				except Exception:
					updated_at = None

			if last_synced_at and updated_at and updated_at <= last_synced_at:
				continue

			md = fetch_document_markdown(client, doc_id)
			if not md:
				continue

			normalized, content_hash = normalize_markdown(md)
			doc_row = {
				"doc_id": doc_id,
				"title": title,
				"url": url,
				"updated_at": updated_at,
				"collection_id": doc.get("collection_id"),
				"collection_name": doc.get("collection_name"),
				"parent_doc_id": doc.get("parentDocumentId"),
				"content_markdown": md,
				"normalized_markdown": normalized,
				"content_hash": content_hash,
			}
			crud.upsert_document(session, doc_row)
			chunks = chunk_markdown(doc_id=doc_id, title=title, url=url, md=normalized)
			processed_chunks = []
			now = datetime.now(timezone.utc)
			for ch in chunks:
				ch["updated_at"] = updated_at or now
				processed_chunks.append(ch)
			count, ids = crud.replace_chunks_for_doc(session, doc_id, processed_chunks)
			stats["docs"] += 1
			stats["chunks"] += count
			session.commit()

			stats["embeddings"] += reindex_doc(doc_id, processed_chunks)

		crud.update_last_synced(session, full=full)
		session.commit()
		log.info("sync_end", stats=stats)
	return stats


