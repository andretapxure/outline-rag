from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from app.settings import settings


def get_embedding_model() -> HuggingFaceEmbedding:
	return HuggingFaceEmbedding(model_name=settings.embedding_model)


