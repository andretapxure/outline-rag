from datetime import datetime, timezone
from typing import Iterable, List, Optional, Tuple
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.db.models import Document, Chunk, SyncState


def upsert_document(session: Session, doc: dict) -> Document:
	existing = session.get(Document, doc["doc_id"])
	if existing:
		for k, v in doc.items():
			setattr(existing, k, v)
		obj = existing
	else:
		obj = Document(**doc)
		session.add(obj)
	return obj


def replace_chunks_for_doc(session: Session, doc_id: str, chunks: Iterable[dict]) -> Tuple[int, List[str]]:
	session.execute(delete(Chunk).where(Chunk.doc_id == doc_id))
	count = 0
	ids: List[str] = []
	for ch in chunks:
		obj = Chunk(**ch)
		session.add(obj)
		count += 1
		ids.append(obj.chunk_id)
	return count, ids


def get_sync_state(session: Session) -> SyncState:
	state = session.scalar(select(SyncState).limit(1))
	if not state:
		state = SyncState(id=1, last_synced_at=None, last_full_sync_at=None)
		session.add(state)
	return state


def update_last_synced(session: Session, full: bool) -> None:
	state = get_sync_state(session)
	now = datetime.now(timezone.utc)
	state.last_synced_at = now
	if full:
		state.last_full_sync_at = now


def list_all_docs(session: Session) -> List[Document]:
	return list(session.scalars(select(Document)))


