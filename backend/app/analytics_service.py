import re
from collections import Counter, defaultdict
from typing import Dict, List
from sqlalchemy.orm import Session

from app.models import Conversation, Feedback, Memory, Message


_STOP_WORDS = {
    "the", "and", "for", "that", "this", "with", "you", "your", "are", "was",
    "have", "has", "had", "not", "but", "what", "when", "where", "which", "who",
    "how", "why", "can", "could", "would", "should", "will", "from", "into",
    "about", "more", "some", "user", "prefers", "interested", "name", "suggest",
    "project", "please", "help", "want", "like", "know", "just", "very", "also",
    "than", "then", "them", "they", "their", "there", "here", "been", "being",
    "final", "year", "student", "using", "build", "make", "need", "good",
    "another", "dislikes", "basic", "beginner", "level", "applied", "work",
    "challenging", "tell", "give", "ideas", "projects", "something",
}

_MULTIWORD_TOPICS = [
    "computer vision",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "computer science",
    "natural language processing",
    "data science",
    "web development",
    "software engineering",
]


def get_user_analytics(db: Session, user_id: int) -> Dict:
    """Compute real analytics directly from SQLite tables for the given user."""
    conversations = db.query(Conversation).filter(Conversation.user_id == user_id).all()
    conv_ids = [c.id for c in conversations]

    messages: List[Message] = []
    if conv_ids:
        messages = (
            db.query(Message)
            .filter(Message.conversation_id.in_(conv_ids))
            .order_by(Message.timestamp.asc())
            .all()
        )

    memories = (
        db.query(Memory)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.created_at.asc())
        .all()
    )

    feedbacks = db.query(Feedback).filter(Feedback.user_id == user_id).all()
    positive_feedback = sum(1 for f in feedbacks if f.rating == "up")
    negative_feedback = sum(1 for f in feedbacks if f.rating == "down")

    # Memory growth grouped by date (YYYY-MM-DD)
    by_date = defaultdict(int)
    for mem in memories:
        date_str = mem.created_at.strftime("%Y-%m-%d") if mem.created_at else "unknown"
        by_date[date_str] += 1

    memory_growth = []
    cumulative = 0
    for date_str in sorted(by_date.keys()):
        count = by_date[date_str]
        cumulative += count
        memory_growth.append({"date": date_str, "count": count, "cumulative": cumulative})

    # Memories by category
    cat_counter = Counter(mem.category for mem in memories)
    memories_by_category = [
        {"category": cat, "count": cnt}
        for cat, cnt in cat_counter.most_common()
    ]

    # Frequently discussed topics from user messages & memories
    topic_counter = Counter()
    corpus_texts = [m.content for m in messages if m.role == "user"] + [mem.memory_text for mem in memories]
    for text in corpus_texts:
        lower = text.lower()
        matched_spans = set()
        for phrase in _MULTIWORD_TOPICS:
            if phrase in lower:
                topic_counter[phrase.title()] += 1
                matched_spans.update(phrase.split())
        for token in re.findall(r"[a-zA-Z]{4,}", lower):
            if token not in _STOP_WORDS and token not in matched_spans:
                topic_counter[token.title()] += 1

    frequent_topics = [
        {"topic": topic, "count": count}
        for topic, count in topic_counter.most_common(8)
    ]

    return {
        "total_conversations": len(conversations),
        "total_messages": len(messages),
        "total_memories": len(memories),
        "total_feedback": len(feedbacks),
        "positive_feedback": positive_feedback,
        "negative_feedback": negative_feedback,
        "memory_growth": memory_growth,
        "frequent_topics": frequent_topics,
        "memories_by_category": memories_by_category,
    }
