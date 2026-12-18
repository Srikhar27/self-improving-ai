from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.memory_extractor import VALID_CATEGORIES
from app.memory_retrieval import rebuild_user_index, search_relevant_memories
from app.models import Memory, User
from app.schemas import MemoryCreate, MemoryOut, MemorySearchResult, MemoryUpdate


router = APIRouter(prefix="/api/memories", tags=["Memories"])


@router.get("", response_model=List[MemoryOut])
def list_memories(
    category: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Memory).filter(Memory.user_id == current_user.id)
    if category and category != "all":
        query = query.filter(Memory.category == category)
    memories = query.order_by(Memory.updated_at.desc(), Memory.id.desc()).all()
    return [MemoryOut.model_validate(m) for m in memories]


@router.get("/search", response_model=List[MemorySearchResult])
def search_memories(
    q: str = Query(..., min_length=1),
    top_k: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Semantic FAISS search
    semantic_hits = search_relevant_memories(
        db=db,
        user_id=current_user.id,
        query=q.strip(),
        top_k=top_k,
        min_similarity=0.18,
        for_chat_context=False,
    )
    results = [
        MemorySearchResult(
            memory=MemoryOut.model_validate(hit["memory"]),
            similarity=hit["similarity"],
        )
        for hit in semantic_hits
    ]
    seen_ids = {r.memory.id for r in results}

    # Include exact substring matches so keyword filtering on dashboard never misses
    lower_q = q.strip().lower()
    all_user_mems = db.query(Memory).filter(Memory.user_id == current_user.id).all()
    for mem in all_user_mems:
        if mem.id not in seen_ids and lower_q in mem.memory_text.lower():
            results.append(
                MemorySearchResult(
                    memory=MemoryOut.model_validate(mem),
                    similarity=0.5,
                )
            )
    return results


@router.post("", response_model=MemoryOut, status_code=status.HTTP_201_CREATED)
def create_memory(
    payload: MemoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = payload.category if payload.category in VALID_CATEGORIES else "important_fact"
    mem = Memory(
        user_id=current_user.id,
        memory_text=payload.memory_text.strip(),
        category=category,
        importance=payload.importance,
        confidence=payload.confidence,
    )
    db.add(mem)
    db.commit()
    db.refresh(mem)
    rebuild_user_index(db, current_user.id)
    return MemoryOut.model_validate(mem)


@router.put("/{memory_id}", response_model=MemoryOut)
def update_memory(
    memory_id: int,
    payload: MemoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mem = (
        db.query(Memory)
        .filter(Memory.id == memory_id, Memory.user_id == current_user.id)
        .first()
    )
    if not mem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")

    if payload.memory_text is not None:
        mem.memory_text = payload.memory_text.strip()
    if payload.category is not None and payload.category in VALID_CATEGORIES:
        mem.category = payload.category
    if payload.importance is not None:
        mem.importance = payload.importance
    if payload.confidence is not None:
        mem.confidence = payload.confidence

    db.commit()
    db.refresh(mem)
    rebuild_user_index(db, current_user.id)
    return MemoryOut.model_validate(mem)


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(
    memory_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mem = (
        db.query(Memory)
        .filter(Memory.id == memory_id, Memory.user_id == current_user.id)
        .first()
    )
    if not mem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")

    db.delete(mem)
    db.commit()
    rebuild_user_index(db, current_user.id)
    return None
