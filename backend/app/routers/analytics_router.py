from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.analytics_service import get_user_analytics
from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import Memory, User
from app.schemas import AnalyticsOut


router = APIRouter(prefix="/api", tags=["Analytics & Settings"])


@router.get("/analytics", response_model=AnalyticsOut)
def read_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = get_user_analytics(db, current_user.id)
    return AnalyticsOut(**data)


@router.get("/settings/status")
def read_system_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    memory_count = db.query(Memory).filter(Memory.user_id == current_user.id).count()
    return {
        "ai_mode": "openai" if settings.has_openai_key else "local_contextual",
        "openai_configured": settings.has_openai_key,
        "openai_model": settings.openai_model,
        "embedding_model": settings.embedding_model,
        "vector_store": "FAISS (IndexFlatIP cosine similarity, per-user isolated)",
        "database": "SQLite",
        "user_memory_count": memory_count,
    }
