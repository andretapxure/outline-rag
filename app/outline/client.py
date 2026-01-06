import structlog
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential_jitter, retry_if_exception_type
from typing import Any, Dict, List, Optional
from app.settings import settings

log = structlog.get_logger()


class OutlineClient:
	def __init__(self, base_url: str, api_key: str) -> None:
		self.base_url = base_url.rstrip("/")
		self.api_key = api_key
		self.timeout = 30.0
		self.headers = {
			"Authorization": f"Bearer {self.api_key}",
			"Content-Type": "application/json",
		}
		self._client = httpx.Client(timeout=self.timeout, headers=self.headers)

	def _url(self, path: str) -> str:
		if path.startswith("http"):
			return path
		return f"{self.base_url}{path}"

	@retry(
		stop=stop_after_attempt(5),
		wait=wait_exponential_jitter(initial=1, max=10),
		retry=retry_if_exception_type(httpx.HTTPError),
		reraise=True,
	)
	def _post(self, path: str, json: Dict[str, Any]) -> Dict[str, Any]:
		url = self._url(path)
		resp = self._client.post(url, json=json)
		if resp.status_code in (429, 500, 502, 503, 504):
			log.warning("outline_retryable_error", status=resp.status_code, path=path)
			resp.raise_for_status()
		resp.raise_for_status()
		return resp.json()

	def probe_auth(self) -> bool:
		try:
			# Using collections.list as a cheap probe
			_ = self.list_collections(limit=1)
			return True
		except Exception as e:
			log.error("outline_probe_auth_failed", error=str(e))
			return False

	def list_collections(self, offset: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
		path = settings.outline_endpoint_collections
		data = {"offset": offset, "limit": limit}
		res = self._post(path, json=data)
		collections = res.get("data") or res.get("collections") or []
		return collections

	def list_documents(self, collection_id: Optional[str] = None, offset: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
		path = settings.outline_endpoint_documents
		data: Dict[str, Any] = {"offset": offset, "limit": limit}
		if collection_id:
			data["collectionId"] = collection_id
		res = self._post(path, json=data)
		docs = res.get("data") or res.get("documents") or []
		return docs

	def document_info(self, doc_id: str) -> Dict[str, Any]:
		path = settings.outline_endpoint_document_info
		data = {"id": doc_id}
		res = self._post(path, json=data)
		return res.get("data") or res


