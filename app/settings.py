from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

	app_name: str = "outline-rag"
	log_level: str = "INFO"

	# Outline
	outline_base_url: str
	outline_api_key: str
	outline_endpoint_collections: str = "/api/collections.list"
	outline_endpoint_documents: str = "/api/documents.list"
	outline_endpoint_document_info: str = "/api/documents.info"

	# DB
	database_url: str

	# CORS
	allowed_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

	# Models
	embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
	cross_encoder_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

	# Generation (optional)
	openai_api_key: str | None = None
	openai_model: str = "gpt-4o-mini"
	answer_mode: str = "extractive"  # "generative" | "extractive"


settings = Settings()  # type: ignore[call-arg]


