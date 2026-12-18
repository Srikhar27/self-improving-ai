from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


MEMORY_CATEGORIES = (
    "personal_info",
    "learning_preference",
    "interest",
    "skill",
    "goal",
    "important_fact",
)


# --- Auth ---
class UserRegister(BaseModel):
    username: str = Field(..., min_length=2, max_length=80)
    email: str = Field(..., min_length=4, max_length=120)
    password: str = Field(..., min_length=4, max_length=128)


class UserLogin(BaseModel):
    username_or_email: str = Field(..., min_length=2)
    password: str = Field(..., min_length=1)


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Conversations & Chat ---
class ConversationCreate(BaseModel):
    title: Optional[str] = Field(default="New Chat", max_length=200)


class ConversationUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class UsedMemoryOut(BaseModel):
    id: int
    memory_text: str
    category: str
    importance: float
    confidence: float
    similarity: float


class FeedbackOut(BaseModel):
    id: int
    message_id: int
    rating: str
    feedback_text: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AttachmentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    file_kind: str
    size_bytes: int


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    timestamp: datetime
    used_memories: List[UsedMemoryOut] = []
    context_summary: Optional[str] = None
    attachments: List[AttachmentOut] = []
    feedback: Optional[FeedbackOut] = None


class ConversationOut(BaseModel):
    id: int
    user_id: int
    title: str
    created_at: datetime
    message_count: int = 0

    model_config = {"from_attributes": True}


class ConversationDetail(BaseModel):
    id: int
    user_id: int
    title: str
    created_at: datetime
    messages: List[MessageOut] = []


class ChatSendRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(..., min_length=1, max_length=4000)
    attachment_ids: List[int] = []


class MessageEditRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)


class UserFileOut(BaseModel):
    id: int
    user_id: int
    conversation_id: Optional[int] = None
    filename: str
    content_type: str
    file_kind: str
    size_bytes: int
    has_extracted_text: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class MemoryOut(BaseModel):
    id: int
    user_id: int
    memory_text: str
    category: str
    importance: float
    confidence: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChatSendResponse(BaseModel):
    conversation: ConversationOut
    user_message: MessageOut
    assistant_message: MessageOut
    extracted_memories: List[MemoryOut] = []
    used_memories: List[UsedMemoryOut] = []
    context_summary: str
    ai_mode: str


# --- Memories ---
class MemoryCreate(BaseModel):
    memory_text: str = Field(..., min_length=2, max_length=1000)
    category: str = Field(default="important_fact")
    importance: float = Field(default=0.8, ge=0.0, le=1.0)
    confidence: float = Field(default=0.9, ge=0.0, le=1.0)


class MemoryUpdate(BaseModel):
    memory_text: Optional[str] = Field(default=None, min_length=2, max_length=1000)
    category: Optional[str] = None
    importance: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class MemorySearchResult(BaseModel):
    memory: MemoryOut
    similarity: float


# --- Feedback ---
class FeedbackCreate(BaseModel):
    message_id: int
    rating: str = Field(..., pattern="^(up|down)$")
    feedback_text: Optional[str] = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    feedback: FeedbackOut
    detected_issues: List[str] = []
    updated_memories: List[MemoryOut] = []
    improvement_summary: str


# --- Analytics ---
class MemoryGrowthPoint(BaseModel):
    date: str
    count: int
    cumulative: int


class TopicCount(BaseModel):
    topic: str
    count: int


class CategoryCount(BaseModel):
    category: str
    count: int


class AnalyticsOut(BaseModel):
    total_conversations: int
    total_messages: int
    total_memories: int
    total_feedback: int
    positive_feedback: int
    negative_feedback: int
    memory_growth: List[MemoryGrowthPoint]
    frequent_topics: List[TopicCount]
    memories_by_category: List[CategoryCount]
