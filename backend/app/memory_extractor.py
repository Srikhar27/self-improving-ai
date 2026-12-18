import json
import re
from typing import Dict, List, Optional, Tuple
from openai import OpenAI
from sqlalchemy.orm import Session

from app.config import settings
from app.embeddings import embed_text
from app.models import Memory
from app.memory_retrieval import rebuild_user_index


VALID_CATEGORIES = {
    "personal_info",
    "learning_preference",
    "interest",
    "skill",
    "goal",
    "important_fact",
}


def _cosine(a, b) -> float:
    return float((a * b).sum())


def _clean_phrase(text: str) -> str:
    text = text.strip().strip(".,;!?\"'")
    return re.sub(r"\s+", " ", text)


def _extract_with_rules(message: str) -> List[Dict]:
    """
    Deterministic NLP rule-based extractor for personal facts, education,
    preferences, interests, skills, and goals.
    """
    candidates: List[Dict] = []
    sentences = re.split(r"(?<=[.!?])\s+|\.(?=[A-Za-z])|\n+", message.strip())

    for sentence in sentences:
        s = sentence.strip()
        if not s or len(s) < 4:
            continue

        # 1. Name extraction
        name_match = re.search(
            r"(?i:\b(?:my name is|call me))\s+([A-Za-z]{2,30})(?:\b|[.,!?])"
            r"|(?i:\b(?:i'm|i am))\s+([A-Z][a-zA-Z]{1,30})(?:\b|[.,!?])",
            s,
        )
        if name_match:
            candidate_name = (name_match.group(1) or name_match.group(2) or "").strip()
            # Guard against false positives like "I am Interested" or "I am Final"
            stop_words = {
                "a", "an", "the", "more", "interested", "final", "student",
                "studying", "working", "learning", "looking", "trying", "good",
                "planning", "building", "preparing", "happy", "glad", "sorry",
            }
            if candidate_name and candidate_name.lower() not in stop_words:
                candidates.append(
                    {
                        "memory_text": f"User's name is {candidate_name[0].upper() + candidate_name[1:]}",
                        "category": "personal_info",
                        "importance": 0.95,
                        "confidence": 0.95,
                        "supersedes_keywords": ["name is"],
                    }
                )

        # 2. Education / Role / Background
        edu_match = re.search(
            r"\b(?:i am|i'm)\s+(?:a|an)\s+([^.,;!?]{4,60}?\b(?:student|engineer|developer|researcher|designer|analyst|intern|scientist|graduate|undergraduate|freshman|sophomore|junior|senior|manager|executive|specialist|coordinator|officer|recruiter|consultant|marketer|accountant|teacher|associate|writer)\b)",
            s,
            re.IGNORECASE,
        )
        if edu_match:
            role_desc = _clean_phrase(edu_match.group(1))
            candidates.append(
                {
                    "memory_text": f"User is a {role_desc}",
                    "category": "personal_info",
                    "importance": 0.92,
                    "confidence": 0.92,
                    "supersedes_keywords": ["student", "user is a"],
                }
            )
        else:
            study_match = re.search(
                r"\b(?:i study|i am studying|i'm studying|my major is|i major in)\s+([^.,;!?]{2,80})",
                s,
                re.IGNORECASE,
            )
            if study_match:
                subj = _clean_phrase(study_match.group(1))
                candidates.append(
                    {
                        "memory_text": f"User studies {subj}",
                        "category": "personal_info",
                        "importance": 0.88,
                        "confidence": 0.90,
                        "supersedes_keywords": ["studies"],
                    }
                )

        # 3. Dislikes / Negative preference corrections
        dislike_match = re.search(
            r"\b(?:i don't like|i do not like|i dislike|not interested in|avoid|stop suggesting|too basic)\s*([^.,;!?]{0,90})",
            s,
            re.IGNORECASE,
        )
        if dislike_match:
            disliked = _clean_phrase(dislike_match.group(1))
            if "too basic" in s.lower() or "basic" in disliked.lower():
                candidates.append(
                    {
                        "memory_text": "User dislikes basic or beginner-level projects and prefers challenging applied work",
                        "category": "learning_preference",
                        "importance": 0.92,
                        "confidence": 0.92,
                        "demote_keywords": ["basic", "beginner", "calculator"],
                    }
                )
            elif disliked:
                candidates.append(
                    {
                        "memory_text": f"User dislikes {disliked}",
                        "category": "learning_preference",
                        "importance": 0.85,
                        "confidence": 0.86,
                    }
                )

        # 4. Interests & preference shifts ("I am more interested in ...", "I prefer AI and ...")
        interest_match = re.search(
            r"\b(?:i am more interested in|i'm more interested in|i am interested in|i'm interested in|my interest is|i love|i really enjoy|i want to focus on|i focus on)\s+([^.,;!?]{2,90})",
            s,
            re.IGNORECASE,
        )
        if interest_match:
            topic = _clean_phrase(interest_match.group(1))
            is_shift = "more interested" in s.lower() or "focus on" in s.lower()
            candidates.append(
                {
                    "memory_text": f"User is interested in {topic}",
                    "category": "interest",
                    "importance": 0.96 if is_shift else 0.88,
                    "confidence": 0.93,
                    "demote_keywords": ["basic", "calculator"] if is_shift else [],
                }
            )

        # 5. Learning preferences / general preferences
        pref_match = re.search(
            r"\b(?:i prefer|i like learning|i learn best|i like|my preference is)\s+([^.,;!?]{3,100})",
            s,
            re.IGNORECASE,
        )
        if pref_match:
            pref = _clean_phrase(pref_match.group(1))
            # Classify as interest if it mentions domain/projects vs learning style
            is_learning_style = any(
                w in pref.lower()
                for w in ("learn", "example", "tutorial", "hands-on", "practical", "video", "reading", "step", "concise", "detailed")
            )
            cat = "learning_preference" if is_learning_style else "interest"
            if any(w in pref.lower() for w in ("project", "ai", "computer vision", "ml", "web", "backend", "frontend")):
                cat = "interest" if not is_learning_style else "learning_preference"
            candidates.append(
                {
                    "memory_text": f"User prefers {pref}",
                    "category": cat,
                    "importance": 0.90,
                    "confidence": 0.90,
                }
            )

        # 6. Skills
        skill_match = re.search(
            r"\b(?:i know|i am skilled in|i'm skilled in|i have experience with|i work with|i use|i am proficient in)\s+([^.,;!?]{2,90})",
            s,
            re.IGNORECASE,
        )
        if skill_match:
            skills = _clean_phrase(skill_match.group(1))
            candidates.append(
                {
                    "memory_text": f"User has skills in {skills}",
                    "category": "skill",
                    "importance": 0.84,
                    "confidence": 0.88,
                }
            )

        # 7. Goals (including interviews, career targets, and learning goals)
        interview_match = re.search(
            r"\b(?:i have an? interview|preparing for an? interview|interviewing)\s+(?:on|for)?\s*(?:the\s+role\s+of\s+)?([a-zA-Z0-9\s\-/+]{2,60}?)(?=\s+(?:so|and|because|to)\b|[.,;!?]|$)",
            s,
            re.IGNORECASE,
        )
        if interview_match:
            role_name = _clean_phrase(interview_match.group(1))
            if role_name and role_name.lower() not in {"a", "an", "the"}:
                candidates.append(
                    {
                        "memory_text": f"User is preparing for a {role_name} interview",
                        "category": "goal",
                        "importance": 0.94,
                        "confidence": 0.94,
                        "demote_keywords": ["interview"],
                    }
                )

        is_question = s.strip().endswith("?") or bool(
            re.match(r"^(?:what|which|how|why|where|when|who|can|could|should|would)\b", s.strip(), re.IGNORECASE)
        )
        goal_match = re.search(
            r"\b(?:my goal is|i want to become|i want to build|i am preparing for|i'm preparing for|i aim to|i plan to|i want to learn)\s+([^.,;!?]{3,100})",
            s,
            re.IGNORECASE,
        )
        if goal_match and not is_question:
            goal = _clean_phrase(goal_match.group(1))
            candidates.append(
                {
                    "memory_text": f"User's goal is to {goal}",
                    "category": "goal",
                    "importance": 0.88,
                    "confidence": 0.88,
                }
            )

        # 8. Important facts (location, favorite, deadline, etc.)
        fact_match = re.search(
            r"\b(?:i live in|i am based in|i'm from|my favorite\s+\w+\s+is|i have a)\s+([^.,;!?]{2,80})",
            s,
            re.IGNORECASE,
        )
        if fact_match:
            full_phrase = _clean_phrase(s)
            candidates.append(
                {
                    "memory_text": full_phrase,
                    "category": "important_fact",
                    "importance": 0.68,
                    "confidence": 0.85,
                }
            )

    # Deduplicate within the same turn
    deduped: List[Dict] = []
    seen_texts = set()
    for item in candidates:
        key = item["memory_text"].lower()
        if key not in seen_texts:
            seen_texts.add(key)
            deduped.append(item)
    return deduped


def _extract_with_openai(message: str) -> Optional[List[Dict]]:
    """Optionally use OpenAI structured extraction if an API key is configured."""
    if not settings.has_openai_key:
        return None
    try:
        client_kwargs = {"api_key": settings.openai_api_key}
        if settings.openai_base_url.strip():
            client_kwargs["base_url"] = settings.openai_base_url.strip()
        client = OpenAI(**client_kwargs)
        prompt = (
            "Extract long-term user memories from the message below. "
            "Only extract durable facts, personal info, learning preferences, interests, skills, or goals. "
            "Do NOT extract generic questions.\n"
            f"Valid categories: {sorted(VALID_CATEGORIES)}\n"
            "Return JSON with key 'memories' containing a list of objects: "
            '{"memory_text": str, "category": str, "importance": float(0-1), "confidence": float(0-1)}.\n\n'
            f"User message: {message}"
        )
        resp = client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=400,
        )
        content = resp.choices[0].message.content or "{}"
        data = json.loads(content)
        raw_memories = data.get("memories", [])
        cleaned = []
        for item in raw_memories:
            text = _clean_phrase(str(item.get("memory_text", "")))
            cat = str(item.get("category", "important_fact"))
            if cat not in VALID_CATEGORIES:
                cat = "important_fact"
            if len(text) >= 4:
                cleaned.append(
                    {
                        "memory_text": text,
                        "category": cat,
                        "importance": float(max(0.1, min(1.0, item.get("importance", 0.8)))),
                        "confidence": float(max(0.1, min(1.0, item.get("confidence", 0.85)))),
                    }
                )
        return cleaned
    except Exception:
        return None


def extract_and_store_memories(db: Session, user_id: int, message: str) -> List[Memory]:
    """
    Extract long-term memories from a user message, resolve duplicates/updates,
    persist them to SQLite, and refresh the user's FAISS index.
    """
    extracted = _extract_with_rules(message)
    llm_extracted = _extract_with_openai(message)
    if llm_extracted:
        # Merge LLM findings that aren't already captured by rules
        existing_lower = {m["memory_text"].lower() for m in extracted}
        for item in llm_extracted:
            if item["memory_text"].lower() not in existing_lower:
                extracted.append(item)

    if not extracted:
        return []

    existing_memories = db.query(Memory).filter(Memory.user_id == user_id).all()
    existing_vecs: List[Tuple[Memory, object]] = [
        (mem, embed_text(mem.memory_text)) for mem in existing_memories
    ]

    saved_memories: List[Memory] = []

    for item in extracted:
        text = item["memory_text"]
        category = item["category"] if item["category"] in VALID_CATEGORIES else "important_fact"
        importance = float(item.get("importance", 0.8))
        confidence = float(item.get("confidence", 0.85))
        new_vec = embed_text(text)

        # Demote superseded/conflicting memories if signaled
        for kw in item.get("demote_keywords", []):
            for mem, _ in existing_vecs:
                if kw in mem.memory_text.lower() and "dislike" not in mem.memory_text.lower():
                    mem.importance = max(0.2, round(mem.importance - 0.35, 2))

        # Check for semantic duplicate or direct attribute update
        matched_mem: Optional[Memory] = None
        best_sim = 0.0
        for mem, vec in existing_vecs:
            sim = _cosine(new_vec, vec)
            if sim > best_sim:
                best_sim = sim
                matched_mem = mem

            # Direct name update check
            if "user's name is" in text.lower() and "user's name is" in mem.memory_text.lower():
                matched_mem = mem
                best_sim = 0.99
                break

        if matched_mem is not None and best_sim >= 0.84:
            matched_mem.memory_text = text
            matched_mem.category = category
            matched_mem.importance = max(matched_mem.importance, importance)
            matched_mem.confidence = max(matched_mem.confidence, confidence)
            saved_memories.append(matched_mem)
        else:
            new_mem = Memory(
                user_id=user_id,
                memory_text=text,
                category=category,
                importance=importance,
                confidence=confidence,
            )
            db.add(new_mem)
            db.flush()
            existing_vecs.append((new_mem, new_vec))
            saved_memories.append(new_mem)

    db.commit()
    for mem in saved_memories:
        db.refresh(mem)

    rebuild_user_index(db, user_id)
    return saved_memories
