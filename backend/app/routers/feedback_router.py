from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.feedback_service import process_feedback
from app.models import Conversation, Message, User
from app.schemas import FeedbackCreate, FeedbackOut, FeedbackResponse, MemoryOut


router = APIRouter(prefix="/api/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackResponse)
def submit_feedback(
    payload: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    message = (
        db.query(Message)
        .join(Conversation, Message.conversation_id == Conversation.id)
        .filter(Message.id == payload.message_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not message:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    if message.role != "assistant":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Feedback can only be submitted on assistant responses",
        )

    fb, issues, updated_memories, summary = process_feedback(
        db=db,
        user_id=current_user.id,
        message=message,
        rating=payload.rating,
        feedback_text=payload.feedback_text,
    )

    return FeedbackResponse(
        feedback=FeedbackOut.model_validate(fb),
        detected_issues=issues,
        updated_memories=[MemoryOut.model_validate(m) for m in updated_memories],
        improvement_summary=summary,
    )
