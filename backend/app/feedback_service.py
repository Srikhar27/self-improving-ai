import json
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session

from app.memory_extractor import extract_and_store_memories
from app.memory_retrieval import rebuild_user_index
from app.models import Feedback, Memory, Message


def _detect_issues(rating: str, feedback_text: Optional[str], assistant_content: str) -> List[str]:
    """Identify potential response problems from feedback rating and text."""
    if rating == "up":
        return []

    issues: List[str] = []
    text = (feedback_text or "").lower()

    if any(w in text for w in ("basic", "simple", "beginner", "easy", "trivial")):
        issues.append("too_basic")
    if any(w in text for w in ("prefer", "interest", "instead", "rather", "not what i", "mismatch", "personalized")):
        issues.append("preference_mismatch")
    if any(w in text for w in ("long", "verbose", "too much", "wordy")):
        issues.append("too_verbose")
    if any(w in text for w in ("short", "brief", "incomplete", "more detail")):
        issues.append("insufficient_detail")
    if any(w in text for w in ("wrong", "incorrect", "error", "inaccurate", "hallucinat")):
        issues.append("inaccurate_content")
    if any(w in text for w in ("off topic", "unrelated", "irrelevant")):
        issues.append("off_topic")

    if not issues:
        issues.append("needs_better_personalization")
    return issues


def process_feedback(
    db: Session,
    user_id: int,
    message: Message,
    rating: str,
    feedback_text: Optional[str] = None,
) -> Tuple[Feedback, List[str], List[Memory], str]:
    """
    Store user feedback, diagnose response issues, update relevant preferences
    in long-term memory, and refresh the user's FAISS vector store.
    """
    existing = (
        db.query(Feedback)
        .filter(Feedback.message_id == message.id, Feedback.user_id == user_id)
        .first()
    )
    if existing:
        existing.rating = rating
        existing.feedback_text = feedback_text
        fb = existing
    else:
        fb = Feedback(
            message_id=message.id,
            user_id=user_id,
            rating=rating,
            feedback_text=feedback_text,
        )
        db.add(fb)

    db.commit()
    db.refresh(fb)

    issues = _detect_issues(rating, feedback_text, message.content)
    updated_memories: List[Memory] = []

    if rating == "down":
        # 1. Lower confidence slightly on memories used if there was a preference mismatch
        if message.used_memories_json and "preference_mismatch" in issues:
            try:
                used = json.loads(message.used_memories_json)
                used_ids = [item.get("id") for item in used if item.get("id")]
                if used_ids:
                    for mem in db.query(Memory).filter(Memory.user_id == user_id, Memory.id.in_(used_ids)).all():
                        mem.confidence = max(0.35, round(mem.confidence - 0.1, 2))
            except Exception:
                pass

        # 2. Extract explicit corrections/preferences from feedback_text
        if feedback_text and feedback_text.strip():
            extracted = extract_and_store_memories(db, user_id, feedback_text.strip())
            updated_memories.extend(extracted)

            # If user supplied freeform correction that rules didn't catch, store a feedback memory
            if not extracted:
                correction_mem = Memory(
                    user_id=user_id,
                    memory_text=f"User feedback preference: {feedback_text.strip()}",
                    category="learning_preference",
                    importance=0.90,
                    confidence=0.90,
                )
                db.add(correction_mem)
                db.commit()
                db.refresh(correction_mem)
                updated_memories.append(correction_mem)
                rebuild_user_index(db, user_id)
        else:
            # Record generic signal to avoid overly basic/generic answers
            note = Memory(
                user_id=user_id,
                memory_text="User expects deeper, more tailored responses rather than generic answers",
                category="learning_preference",
                importance=0.78,
                confidence=0.75,
            )
            db.add(note)
            db.commit()
            db.refresh(note)
            updated_memories.append(note)
            rebuild_user_index(db, user_id)

        summary = (
            f"Feedback recorded (issues detected: {', '.join(issues)}). "
            f"Updated {len(updated_memories)} preference memory item(s) for future context retrieval."
        )
    else:
        # Positive feedback reinforces memories used in that response
        if message.used_memories_json:
            try:
                used = json.loads(message.used_memories_json)
                used_ids = [item.get("id") for item in used if item.get("id")]
                if used_ids:
                    for mem in db.query(Memory).filter(Memory.user_id == user_id, Memory.id.in_(used_ids)).all():
                        mem.confidence = min(1.0, round(mem.confidence + 0.05, 2))
                        mem.importance = min(1.0, round(mem.importance + 0.03, 2))
                        updated_memories.append(mem)
                    db.commit()
            except Exception:
                pass

        if feedback_text and feedback_text.strip():
            extracted = extract_and_store_memories(db, user_id, feedback_text.strip())
            updated_memories.extend(extracted)

        summary = (
            "Positive feedback recorded. Reinforced confidence of retrieved memories used in this response."
        )

    return fb, issues, updated_memories, summary
