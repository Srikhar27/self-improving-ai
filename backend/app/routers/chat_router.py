import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai_service import generate_chat_response
from app.auth import get_current_user
from app.database import get_db
from app.memory_extractor import extract_and_store_memories
from app.models import Conversation, Feedback, Message, User, UserFile
from app.schemas import (
    AttachmentOut,
    ChatSendRequest,
    ChatSendResponse,
    ConversationCreate,
    ConversationDetail,
    ConversationOut,
    ConversationUpdate,
    FeedbackOut,
    MemoryOut,
    MessageEditRequest,
    MessageOut,
    UsedMemoryOut,
)


router = APIRouter(prefix="/api", tags=["Chat & Conversations"])


def _serialize_message(msg: Message, feedback_map: dict) -> MessageOut:
    used_memories = []
    if msg.used_memories_json:
        try:
            used_memories = [UsedMemoryOut(**item) for item in json.loads(msg.used_memories_json)]
        except Exception:
            used_memories = []

    attachments = []
    if msg.attachments_json:
        try:
            attachments = [AttachmentOut(**item) for item in json.loads(msg.attachments_json)]
        except Exception:
            attachments = []

    fb = feedback_map.get(msg.id)
    return MessageOut(
        id=msg.id,
        conversation_id=msg.conversation_id,
        role=msg.role,
        content=msg.content,
        timestamp=msg.timestamp,
        used_memories=used_memories,
        context_summary=msg.context_summary,
        attachments=attachments,
        feedback=FeedbackOut.model_validate(fb) if fb else None,
    )


def _auto_title(message: str) -> str:
    cleaned = " ".join(message.strip().split())
    if len(cleaned) <= 44:
        return cleaned
    return cleaned[:41].rstrip() + "..."


@router.get("/conversations", response_model=List[ConversationOut])
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversations = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc(), Conversation.id.desc())
        .all()
    )
    results: List[ConversationOut] = []
    for conv in conversations:
        msg_count = db.query(Message).filter(Message.conversation_id == conv.id).count()
        results.append(
            ConversationOut(
                id=conv.id,
                user_id=conv.user_id,
                title=conv.title,
                created_at=conv.created_at,
                message_count=msg_count,
            )
        )
    return results


@router.post("/conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = Conversation(
        user_id=current_user.id,
        title=(payload.title or "New Chat").strip() or "New Chat",
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        user_id=conv.user_id,
        title=conv.title,
        created_at=conv.created_at,
        message_count=0,
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.timestamp.asc(), Message.id.asc())
        .all()
    )
    msg_ids = [m.id for m in messages]
    feedback_map = {}
    if msg_ids:
        fbs = (
            db.query(Feedback)
            .filter(Feedback.user_id == current_user.id, Feedback.message_id.in_(msg_ids))
            .all()
        )
        feedback_map = {fb.message_id: fb for fb in fbs}

    return ConversationDetail(
        id=conv.id,
        user_id=conv.user_id,
        title=conv.title,
        created_at=conv.created_at,
        messages=[_serialize_message(m, feedback_map) for m in messages],
    )


@router.patch("/conversations/{conversation_id}", response_model=ConversationOut)
def rename_conversation(
    conversation_id: int,
    payload: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    conv.title = payload.title.strip()
    db.commit()
    db.refresh(conv)
    msg_count = db.query(Message).filter(Message.conversation_id == conv.id).count()
    return ConversationOut(
        id=conv.id,
        user_id=conv.user_id,
        title=conv.title,
        created_at=conv.created_at,
        message_count=msg_count,
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    db.delete(conv)
    db.commit()
    return None


@router.post("/chat", response_model=ChatSendResponse)
def send_chat_message(
    payload: ChatSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_text = payload.message.strip()
    if not user_text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty")

    if payload.conversation_id is not None:
        conv = (
            db.query(Conversation)
            .filter(
                Conversation.id == payload.conversation_id,
                Conversation.user_id == current_user.id,
            )
            .first()
        )
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    else:
        conv = Conversation(user_id=current_user.id, title=_auto_title(user_text))
        db.add(conv)
        db.commit()
        db.refresh(conv)

    recent_messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.timestamp.asc(), Message.id.asc())
        .all()
    )

    if conv.title == "New Chat" and len(recent_messages) == 0:
        conv.title = _auto_title(user_text)

    # Load attached user files (isolated to current_user)
    attached_files: List[UserFile] = []
    if payload.attachment_ids:
        attached_files = (
            db.query(UserFile)
            .filter(UserFile.user_id == current_user.id, UserFile.id.in_(payload.attachment_ids))
            .all()
        )
        for f in attached_files:
            if f.conversation_id is None:
                f.conversation_id = conv.id

    attachments_payload = [
        {
            "id": f.id,
            "filename": f.filename,
            "content_type": f.content_type,
            "file_kind": f.file_kind,
            "size_bytes": f.size_bytes,
        }
        for f in attached_files
    ]

    # 1. Store user message
    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=user_text,
        attachments_json=json.dumps(attachments_payload) if attachments_payload else None,
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # 2. Extract and store long-term memories from user message (updates FAISS index)
    extracted_memories = extract_and_store_memories(db, current_user.id, user_text)

    # 3. Retrieve relevant memories & generate context-aware response
    reply_text, used_memories_list, context_summary, ai_mode = generate_chat_response(
        db=db,
        user_id=current_user.id,
        user_message=user_text,
        recent_messages=recent_messages,
        attached_files=attached_files,
    )

    # 4. Store assistant response with retrieved memory snapshot
    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=reply_text,
        used_memories_json=json.dumps(used_memories_list),
        context_summary=context_summary,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    msg_count = db.query(Message).filter(Message.conversation_id == conv.id).count()

    return ChatSendResponse(
        conversation=ConversationOut(
            id=conv.id,
            user_id=conv.user_id,
            title=conv.title,
            created_at=conv.created_at,
            message_count=msg_count,
        ),
        user_message=_serialize_message(user_msg, {}),
        assistant_message=_serialize_message(assistant_msg, {}),
        extracted_memories=[MemoryOut.model_validate(m) for m in extracted_memories],
        used_memories=[UsedMemoryOut(**m) for m in used_memories_list],
        context_summary=context_summary,
        ai_mode=ai_mode,
    )


@router.put("/chat/messages/{message_id}", response_model=ChatSendResponse)
def edit_user_message_and_regenerate(
    message_id: int,
    payload: MessageEditRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Edit an existing user query, prune stale downstream replies, and regenerate the AI response."""
    new_text = payload.message.strip()
    if not new_text:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty")

    user_msg = (
        db.query(Message)
        .join(Conversation, Message.conversation_id == Conversation.id)
        .filter(Message.id == message_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not user_msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    if user_msg.role != "user":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only user queries can be edited")

    conv = db.query(Conversation).filter(Conversation.id == user_msg.conversation_id).first()

    # Remove messages that came after this edited user message
    downstream = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id, Message.id > user_msg.id)
        .all()
    )
    for m in downstream:
        db.delete(m)

    user_msg.content = new_text
    db.commit()
    db.refresh(user_msg)

    prior_messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id, Message.id < user_msg.id)
        .order_by(Message.timestamp.asc(), Message.id.asc())
        .all()
    )

    attached_files: List[UserFile] = []
    if user_msg.attachments_json:
        try:
            att_ids = [item.get("id") for item in json.loads(user_msg.attachments_json) if item.get("id")]
            if att_ids:
                attached_files = (
                    db.query(UserFile)
                    .filter(UserFile.user_id == current_user.id, UserFile.id.in_(att_ids))
                    .all()
                )
        except Exception:
            attached_files = []

    extracted_memories = extract_and_store_memories(db, current_user.id, new_text)
    reply_text, used_memories_list, context_summary, ai_mode = generate_chat_response(
        db=db,
        user_id=current_user.id,
        user_message=new_text,
        recent_messages=prior_messages,
        attached_files=attached_files,
    )

    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=reply_text,
        used_memories_json=json.dumps(used_memories_list),
        context_summary=context_summary,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    msg_count = db.query(Message).filter(Message.conversation_id == conv.id).count()

    return ChatSendResponse(
        conversation=ConversationOut(
            id=conv.id,
            user_id=conv.user_id,
            title=conv.title,
            created_at=conv.created_at,
            message_count=msg_count,
        ),
        user_message=_serialize_message(user_msg, {}),
        assistant_message=_serialize_message(assistant_msg, {}),
        extracted_memories=[MemoryOut.model_validate(m) for m in extracted_memories],
        used_memories=[UsedMemoryOut(**m) for m in used_memories_list],
        context_summary=context_summary,
        ai_mode=ai_mode,
    )
