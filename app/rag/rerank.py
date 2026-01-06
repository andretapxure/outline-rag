from typing import List, Dict, Any
from sentence_transformers import CrossEncoder
from functools import lru_cache
from app.settings import settings


@lru_cache(maxsize=1)
def _get_cross_encoder() -> CrossEncoder:
	return CrossEncoder(settings.cross_encoder_model)


def rerank(question: str, retrieved: List[Dict[str, Any]], top_n: int = 8) -> List[Dict[str, Any]]:
	if not retrieved:
		return []
	model = _get_cross_encoder()
	pairs = [(question, r["text"]) for r in retrieved]
	scores = model.predict(pairs)
	with_scores = []
	for r, s in zip(retrieved, scores):
		r2 = dict(r)
		r2["rerank_score"] = float(s)
		with_scores.append(r2)
	with_scores.sort(key=lambda x: x["rerank_score"], reverse=True)
	return with_scores[:top_n]


