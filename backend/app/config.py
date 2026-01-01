from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # OpenRouter
    openrouter_api_key: str = ""
    llm_models: str = "meta-llama/llama-3.1-8b-instruct:free,mistralai/mistral-7b-instruct:free,deepseek/deepseek-chat:free"

    # Embedding
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    # Database
    database_url: str = "postgresql://raguser:ragpassword123@localhost:5432/ragdb"

    # Directories
    upload_dir: str = "/app/data/uploads"
    chroma_dir: str = "/app/data/chroma"

    # App settings
    max_upload_size: int = 100 * 1024 * 1024  # 100MB
    chunk_size: int = 1024
    chunk_overlap: int = 200
    top_k: int = 5

    @property
    def llm_model_list(self) -> List[str]:
        return [m.strip() for m in self.llm_models.split(",")]

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()

# Ensure directories exist
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.chroma_dir, exist_ok=True)
