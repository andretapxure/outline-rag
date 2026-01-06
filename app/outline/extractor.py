from typing import Dict, Generator, Iterable, List, Optional
from datetime import datetime, timezone
import structlog
from app.outline.client import OutlineClient

log = structlog.get_logger()


def paginate_collections(client: OutlineClient, page_size: int = 100) -> Iterable[Dict]:
	offset = 0
	while True:
		batch = client.list_collections(offset=offset, limit=page_size)
		if not batch:
			break
		log.info("outline_collections_page", offset=offset, count=len(batch))
		for col in batch:
			yield col
		offset += page_size


def paginate_documents(client: OutlineClient, collection_id: Optional[str], page_size: int = 100) -> Iterable[Dict]:
	offset = 0
	while True:
		batch = client.list_documents(collection_id=collection_id, offset=offset, limit=page_size)
		if not batch:
			break
		log.info("outline_documents_page", collection_id=collection_id, offset=offset, count=len(batch))
		for doc in batch:
			yield doc
		offset += page_size


def iter_all_documents(client: OutlineClient) -> Generator[Dict, None, None]:
	# List collections (if required), then documents per collection
	collections = list(paginate_collections(client))
	if not collections:
		# fallback: try listing documents globally if collections not needed
		yield from paginate_documents(client, None)
		return
	for col in collections:
		col_id = col.get("id")
		for doc in paginate_documents(client, col_id):
			doc["collection_id"] = col_id
			doc["collection_name"] = col.get("name")
			yield doc


def fetch_document_markdown(client: OutlineClient, doc_id: str) -> Optional[str]:
	info = client.document_info(doc_id)
	# Outline typically returns 'text' (markdown) and 'url'
	markdown = info.get("text") or info.get("content") or None
	return markdown


