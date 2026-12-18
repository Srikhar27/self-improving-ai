import re
from pathlib import Path
from typing import List, Optional
from uuid import uuid4

import jwt
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.memory_extractor import extract_and_store_memories
from app.models import User, UserFile
from app.schemas import UserFileOut


router = APIRouter(prefix="/api/files", tags=["Files & Resumes"])

ALLOWED_EXTENSIONS = {
    ".pdf", ".txt", ".md", ".csv", ".json",
    ".png", ".jpg", ".jpeg", ".webp", ".gif",
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB


def _safe_filename(name: str) -> str:
    base = Path(name or "file").name
    cleaned = re.sub(r"[^a-zA-Z0-9._\- ]+", "_", base).strip()
    return cleaned or "uploaded_file"


def _extract_file_text(path: Path, ext: str) -> str:
    if ext in IMAGE_EXTENSIONS:
        return ""
    if ext == ".pdf":
        try:
            reader = PdfReader(str(path))
            chunks = [page.extract_text() or "" for page in reader.pages[:10]]
            return "\n".join(chunks).strip()[:12000]
        except Exception:
            return ""
    if ext in {".txt", ".md", ".csv", ".json"}:
        try:
            return path.read_text(encoding="utf-8", errors="replace").strip()[:12000]
        except Exception:
            return ""
    return ""


def _serialize_file(f: UserFile) -> UserFileOut:
    return UserFileOut(
        id=f.id,
        user_id=f.user_id,
        conversation_id=f.conversation_id,
        filename=f.filename,
        content_type=f.content_type,
        file_kind=f.file_kind,
        size_bytes=f.size_bytes,
        has_extracted_text=bool(f.extracted_text and f.extracted_text.strip()),
        created_at=f.created_at,
    )


@router.get("", response_model=List[UserFileOut])
def list_files(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    files = (
        db.query(UserFile)
        .filter(UserFile.user_id == current_user.id)
        .order_by(UserFile.created_at.desc(), UserFile.id.desc())
        .all()
    )
    return [_serialize_file(f) for f in files]


@router.post("/upload", response_model=UserFileOut, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    file_kind: Optional[str] = Form(default=None),
    conversation_id: Optional[int] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_name = _safe_filename(file.filename or "upload")
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    raw_bytes = await file.read()
    if len(raw_bytes) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10 MB limit",
        )

    user_dir = Path(settings.uploads_dir) / f"user_{current_user.id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    dest_path = user_dir / f"{uuid4().hex}_{safe_name}"
    dest_path.write_bytes(raw_bytes)

    detected_kind = file_kind
    if not detected_kind:
        if ext in IMAGE_EXTENSIONS:
            detected_kind = "image"
        elif any(k in safe_name.lower() for k in ("resume", "cv")):
            detected_kind = "resume"
        else:
            detected_kind = "document"

    extracted_text = _extract_file_text(dest_path, ext)

    record = UserFile(
        user_id=current_user.id,
        conversation_id=conversation_id,
        filename=safe_name,
        stored_path=str(dest_path),
        content_type=file.content_type or "application/octet-stream",
        file_kind=detected_kind,
        size_bytes=len(raw_bytes),
        extracted_text=extracted_text or None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # Extract long-term profile/skills from uploaded resumes or text documents
    if extracted_text:
        extract_and_store_memories(db, current_user.id, extracted_text[:3000])

    return _serialize_file(record)


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    token: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    # Allow browser <img>/<a href> previews using ?token=<jwt>
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token required")
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    record = (
        db.query(UserFile)
        .filter(UserFile.id == file_id, UserFile.user_id == user_id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    file_path = Path(record.stored_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File missing on disk")

    return FileResponse(
        path=str(file_path),
        media_type=record.content_type,
        filename=record.filename,
    )


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(UserFile)
        .filter(UserFile.id == file_id, UserFile.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    file_path = Path(record.stored_path)
    if file_path.exists():
        file_path.unlink()

    db.delete(record)
    db.commit()
    return None
