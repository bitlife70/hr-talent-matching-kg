"""Configuration for GraphTalk Backend."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Neo4j (read-only)
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"
    neo4j_database: str = "neo4j"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Notes DB
    notes_db_url: str = "sqlite+aiosqlite:///./notes.db"

    # Query limits
    default_limit: int = 50
    max_limit: int = 500
    max_depth: int = 4

    # Paths
    contract_path: str = str(
        Path(__file__).parent.parent.parent / "shared" / "ontology_contracts" / "hr_contract.json"
    )

    # Server
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
