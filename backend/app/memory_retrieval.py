import json
import re
import threading
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from sqlalchemy.orm import Session

from app.config import settings
from app.embeddings import embed_text, embed_texts, get_embedding_dimension
import faiss
from app.models import Memory


_index_lock = threading.Lock()

# Personalization cues where profile/interest memories are inherently helpful context
_PERSONALIZATION_CUES = (
    "for me",
    "about me",
    "who am i",
    "my name",
    "my background",
    "suggest",
    "recommend",
    "project",
    "idea",
    "career",
    "learn",
    "study",
    "roadmap",
    "practice",
    "prefer",
    "interest",
    "skills",
    "goal",
    "help me",
    "tailor",
    "personalized",
    "interview",
    "preparation",
    "prepare",
    "prep",
    "technologies",
    "tech stack",
    "role",
    "i want to",
    "tell me about yourself",
    "introduce yourself",
    "hire you",
    "strength",
    "weakness",
)


def _index_paths(user_id: int) -> Tuple[Path, Path]:
    base = Path(settings.faiss_index_dir)
    base.mkdir(parents=True, exist_ok=True)
    return base / f"user_{user_id}.faiss", base / f"user_{user_id}.meta.json"


def _save_user_index(user_id: int, index: faiss.Index, memory_ids: List[int]) -> None:
    faiss_path, meta_path = _index_paths(user_id)
    faiss.write_index(index, str(faiss_path))
    meta_path.write_text(json.dumps({"memory_ids": memory_ids}), encoding="utf-8")


def _load_user_index(user_id: int) -> Tuple[faiss.Index | None, List[int]]:
    faiss_path, meta_path = _index_paths(user_id)
    if not faiss_path.exists() or not meta_path.exists():
        return None, []
    try:
        index = faiss.read_index(str(faiss_path))
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return index, [int(mid) for mid in meta.get("memory_ids", [])]
    except Exception:
        return None, []


def rebuild_user_index(db: Session, user_id: int) -> Tuple[faiss.Index, List[int]]:
    """Rebuild a user's isolated FAISS index from SQLite memories and persist it."""
    memories = (
        db.query(Memory)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.id.asc())
        .all()
    )
    dim = get_embedding_dimension()
    index = faiss.IndexFlatIP(dim)
    memory_ids: List[int] = []

    if memories:
        texts = [m.memory_text for m in memories]
        vectors = embed_texts(texts)
        index.add(vectors)
        memory_ids = [m.id for m in memories]

    with _index_lock:
        _save_user_index(user_id, index, memory_ids)
    return index, memory_ids


def ensure_user_index(db: Session, user_id: int) -> Tuple[faiss.Index, List[int]]:
    """Ensure the user's FAISS index exists and matches the DB memory IDs."""
    db_ids = [
        row[0]
        for row in db.query(Memory.id)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.id.asc())
        .all()
    ]
    with _index_lock:
        index, meta_ids = _load_user_index(user_id)

    if index is None or meta_ids != db_ids:
        return rebuild_user_index(db, user_id)
    return index, meta_ids


def delete_user_index_files(user_id: int) -> None:
    faiss_path, meta_path = _index_paths(user_id)
    for path in (faiss_path, meta_path):
        if path.exists():
            path.unlink()


def _is_personalization_query(query: str) -> bool:
    q = query.lower()
    return any(cue in q for cue in _PERSONALIZATION_CUES)


def _keyword_overlap_score(query: str, text: str) -> float:
    q_tokens = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    t_tokens = set(re.findall(r"[a-z0-9]{3,}", text.lower()))
    if not q_tokens or not t_tokens:
        return 0.0
    return len(q_tokens & t_tokens) / max(len(q_tokens), 1)


def search_relevant_memories(
    db: Session,
    user_id: int,
    query: str,
    top_k: int = 5,
    min_similarity: float = 0.28,
    for_chat_context: bool = True,
) -> List[Dict]:
    """
    Search a user's stored memories using FAISS cosine similarity.
    Strictly isolated to `user_id` and filters out unrelated memories.
    """
    index, memory_ids = ensure_user_index(db, user_id)
    if not memory_ids or index.ntotal == 0:
        return []

    query_vec = embed_text(query).reshape(1, -1)
    k = min(len(memory_ids), max(top_k * 3, 10))
    scores, indices = index.search(query_vec, k)

    memories_by_id = {
        m.id: m
        for m in db.query(Memory).filter(Memory.user_id == user_id).all()
    }

    personalization_mode = for_chat_context and _is_personalization_query(query)
    scored_results: List[Dict] = []

    for raw_score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(memory_ids):
            continue
        mem_id = memory_ids[idx]
        mem = memories_by_id.get(mem_id)
        if not mem:
            continue

        sim = float(max(0.0, min(1.0, raw_score)))
        kw_bonus = _keyword_overlap_score(query, mem.memory_text) * 0.12

        # For explicit personalization/recommendation queries, core profile/interest/preference
        # memories with high importance remain eligible if they pass a softer floor,
        # whereas unrelated low-similarity facts (e.g. favorite color) are still excluded.
        effective_threshold = min_similarity
        if personalization_mode and mem.category in (
            "personal_info",
            "interest",
            "learning_preference",
            "goal",
            "skill",
        ) and mem.importance >= 0.75:
            effective_threshold = 0.10

        combined_score = sim + kw_bonus
        if combined_score < effective_threshold and sim < effective_threshold:
            continue

        # Final ranking prioritizes semantic similarity weighted by importance
        rank_score = sim * 0.75 + mem.importance * 0.20 + kw_bonus
        scored_results.append(
            {
                "memory": mem,
                "similarity": round(sim, 4),
                "rank_score": rank_score,
            }
        )

    scored_results.sort(key=lambda item: item["rank_score"], reverse=True)
    return scored_results[:top_k]
