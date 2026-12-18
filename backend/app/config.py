from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    app_name: str = "Self-Improving AI with Memory and Context"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = ""
    secret_key: str = "hackathon-dev-secret-key-change-in-prod"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    database_url: str = f"sqlite:///{(BASE_DIR / 'data' / 'app.db').as_posix()}"
    faiss_index_dir: str = str(BASE_DIR / "data" / "faiss_indexes")
    uploads_dir: str = str(BASE_DIR / "data" / "uploads")
    embedding_model: str = "all-MiniLM-L6-v2"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def has_openai_key(self) -> bool:
        key = (self.openai_api_key or "").strip()
        return bool(key) and key != "your_openai_api_key_here"


settings = Settings()
