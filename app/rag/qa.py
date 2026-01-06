from typing import Dict, List, Any, Tuple
import structlog
from app.settings import settings
from app.rag.generator import generate_explanation_pt

log = structlog.get_logger()


def _diversify_by_doc(reranked: List[Dict[str, Any]], max_chunks: int = 6) -> List[Dict[str, Any]]:
	seen_docs = set()
	selected: List[Dict[str, Any]] = []
	for r in reranked:
		doc_id = r["metadata"].get("doc_id")
		if doc_id not in seen_docs or len(selected) < 3:
			selected.append(r)
			seen_docs.add(doc_id)
		if len(selected) >= max_chunks:
			break
	return selected


def _absolute_outline_url(u: str | None) -> str | None:
	if not u:
		return None
	if u.startswith("http://") or u.startswith("https://"):
		return u
	base = settings.outline_base_url.rstrip("/")
	if u.startswith("/"):
		return f"{base}{u}"
	return f"{base}/{u}"


def build_answer_pt(question: str, reranked: List[Dict[str, Any]]) -> Dict[str, Any]:
	if not reranked:
		return {
			"answer": "Não encontrei isso no knowledge base. Tente reformular a pergunta ou usar termos alternativos.",
			"citations": [],
		}
	contexts = _diversify_by_doc(reranked, max_chunks=6)

	citations: List[Dict[str, Any]] = []
	for i, ctx in enumerate(contexts, start=1):
		md = ctx["metadata"]
		title = md.get("title") or "Documento"
		url = _absolute_outline_url(md.get("url"))
		citations.append(
			{
				"idx": i,
				"title": title,
				"url": url,
				"doc_id": md.get("doc_id"),
				"chunk_id": md.get("chunk_id") or ctx.get("chunk_id"),
				"heading_path": md.get("heading_path"),
			}
		)

	if settings.openai_api_key and settings.answer_mode == "generative":
		answer = generate_explanation_pt(question, contexts)
	else:
		# Fallback extractive list
		parts: List[str] = []
		for i, ctx in enumerate(contexts, start=1):
			snippet = ctx["text"].strip()
			if len(snippet) > 600:
				snippet = snippet[:600].rsplit(" ", 1)[0] + "..."
			parts.append(f"- ({i}) {snippet}")
		answer = (
			"Com base nas fontes abaixo, aqui estão os pontos relevantes:\n\n"
			+ "\n".join(parts)
			+ "\n\nConsulte as fontes [1]-[{}] para detalhes.".format(len(parts))
		)
	return {"answer": answer, "citations": citations}


