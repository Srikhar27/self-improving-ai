from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import Base, engine
from app.routers import (
    analytics_router,
    auth_router,
    chat_router,
    feedback_router,
    files_router,
    memory_router,
)


def _ensure_migrations() -> None:
    """Safely add new nullable columns to existing SQLite tables if missing."""
    if not settings.database_url.startswith("sqlite"):
        return
    with engine.connect() as conn:
        cols = [row[1] for row in conn.execute(text("PRAGMA table_info(messages)")).fetchall()]
        if "attachments_json" not in cols:
            conn.execute(text("ALTER TABLE messages ADD COLUMN attachments_json TEXT"))
            conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _ensure_migrations()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(chat_router.router)
app.include_router(memory_router.router)
app.include_router(feedback_router.router)
app.include_router(analytics_router.router)
app.include_router(files_router.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "ai_mode": "openai" if settings.has_openai_key else "local_contextual",
    }
