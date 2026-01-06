from typing import List, Dict, Any
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core import VectorStoreIndex, StorageContext
from app.rag.embeddings import get_embedding_model
from app.db.vector import get_vector_store


def retrieve_top_k(question: str, top_k: int = 30) -> List[Dict[str, Any]]:
	vs: PGVectorStore = get_vector_store()
	storage_ctx = StorageContext.from_defaults(vector_store=vs)
	embed_model = get_embedding_model()
	index = VectorStoreIndex.from_vector_store(vector_store=vs, storage_context=storage_ctx, embed_model=embed_model)
	retriever = index.as_retriever(similarity_top_k=top_k)
	nodes = retriever.retrieve(question)
	results: List[Dict[str, Any]] = []
	for n in nodes:
		results.append(
			{
				"chunk_id": n.node.node_id,
				"text": n.node.text,
				"score": float(n.score or 0.0),
				"metadata": dict(n.node.metadata or {}),
			}
		)
	return results


