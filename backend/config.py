from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # API Configuration
    api_title: str = "API Documentation Q&A System"
    api_version: str = "1.0.0"
    api_description: str = "AI-powered API documentation answering and code snippet generation"

    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"
    openai_embedding_model: str = "text-embedding-3-small"

    # Database Configuration
    database_url: str = "sqlite:///./api_docs.db"

    # Vector Store Configuration
    vector_store_path: str = "./vector_store"

    # Performance Settings
    max_retrieval_docs: int = 5
    response_timeout: int = 6

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
