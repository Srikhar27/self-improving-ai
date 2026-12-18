import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure backend root is importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.memory_extractor import extract_and_store_memories
from app.memory_retrieval import delete_user_index_files, search_relevant_memories
from app.models import User


@pytest.fixture()
def test_db_and_client(tmp_path):
    db_file = tmp_path / "test_app.db"
    faiss_dir = tmp_path / "faiss_indexes"
    settings.faiss_index_dir = str(faiss_dir)
    settings.uploads_dir = str(tmp_path / "uploads")
    settings.openai_api_key = ""  # Test deterministic local pipeline

    engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield TestingSessionLocal, client
    app.dependency_overrides.clear()


def test_memory_extraction_and_semantic_retrieval(test_db_and_client):
    SessionLocal, _ = test_db_and_client
    db = SessionLocal()
    try:
        user = User(username="rahul", email="rahul@example.com", password_hash="hashed")
        db.add(user)
        db.commit()
        db.refresh(user)

        # Extract personal info & learning preference
        mems1 = extract_and_store_memories(
            db, user.id, "My name is Rahul. I am a final-year computer science student."
        )
        texts1 = [m.memory_text.lower() for m in mems1]
        assert any("rahul" in t for t in texts1)
        assert any("computer science student" in t for t in texts1)

        mems2 = extract_and_store_memories(
            db, user.id, "I prefer learning Python with practical examples."
        )
        assert any("python" in m.memory_text.lower() for m in mems2)

        # Store an unrelated fact
        extract_and_store_memories(db, user.id, "My favorite color is green.")

        # Relevant query retrieves CS & Python memories, not favorite color
        hits = search_relevant_memories(
            db, user.id, "Suggest a Python project for me", top_k=5, min_similarity=0.28
        )
        hit_texts = [h["memory"].memory_text.lower() for h in hits]
        assert any("python" in t or "computer science" in t for t in hit_texts)
        assert not any("green" in t for t in hit_texts)

        # General unrelated query should not pull favorite color
        general_hits = search_relevant_memories(
            db, user.id, "What is the boiling point of water in Celsius?", top_k=3, min_similarity=0.32
        )
        assert len(general_hits) == 0
    finally:
        db.close()


def test_user_memory_isolation(test_db_and_client):
    SessionLocal, _ = test_db_and_client
    db = SessionLocal()
    try:
        user_a = User(username="alice", email="alice@example.com", password_hash="h1")
        user_b = User(username="bob", email="bob@example.com", password_hash="h2")
        db.add_all([user_a, user_b])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)

        extract_and_store_memories(db, user_a.id, "My name is Alice. I am interested in robotics.")
        extract_and_store_memories(db, user_b.id, "My name is Bob. I am interested in web design.")

        alice_hits = search_relevant_memories(db, user_a.id, "Suggest a project for me", top_k=5)
        bob_hits = search_relevant_memories(db, user_b.id, "Suggest a project for me", top_k=5)

        assert all("bob" not in h["memory"].memory_text.lower() for h in alice_hits)
        assert all("alice" not in h["memory"].memory_text.lower() for h in bob_hits)
    finally:
        delete_user_index_files(1)
        delete_user_index_files(2)
        db.close()


def test_hackathon_demo_scenario_and_feedback_loop(test_db_and_client):
    _, client = test_db_and_client

    # Register Rahul
    reg = client.post(
        "/api/auth/register",
        json={"username": "rahul_demo", "email": "rahul_demo@example.com", "password": "secret123"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 1 & 2: Introduce self -> extracts memories
    chat1 = client.post(
        "/api/chat",
        json={"message": "My name is Rahul. I am a final-year computer science student."},
        headers=headers,
    )
    assert chat1.status_code == 200
    data1 = chat1.json()
    assert len(data1["extracted_memories"]) >= 2

    # Step 3 & 4 & 5: Start a NEW conversation and ask for a project
    chat2 = client.post(
        "/api/chat",
        json={"message": "Suggest a project for me."},
        headers=headers,
    )
    assert chat2.status_code == 200
    data2 = chat2.json()
    assert data2["conversation"]["id"] != data1["conversation"]["id"]
    assert len(data2["used_memories"]) >= 1
    assert "computer science" in data2["assistant_message"]["content"].lower()

    # Negative feedback simulation with preference correction
    fb = client.post(
        "/api/feedback",
        json={
            "message_id": data2["assistant_message"]["id"],
            "rating": "down",
            "feedback_text": "I don't like basic projects. I prefer AI and computer vision projects.",
        },
        headers=headers,
    )
    assert fb.status_code == 200
    fb_data = fb.json()
    assert "too_basic" in fb_data["detected_issues"] or "preference_mismatch" in fb_data["detected_issues"]
    assert len(fb_data["updated_memories"]) >= 1

    # Step 6 & 7: Direct chat preference update
    chat3 = client.post(
        "/api/chat",
        json={
            "conversation_id": data2["conversation"]["id"],
            "message": "I am more interested in computer vision.",
        },
        headers=headers,
    )
    assert chat3.status_code == 200

    # Step 8 & 9 & 10: Ask for another recommendation -> Computer Vision project + memories returned
    chat4 = client.post(
        "/api/chat",
        json={
            "conversation_id": data2["conversation"]["id"],
            "message": "Suggest another project for me.",
        },
        headers=headers,
    )
    assert chat4.status_code == 200
    data4 = chat4.json()
    assert "computer vision" in data4["assistant_message"]["content"].lower()
    assert any("computer vision" in m["memory_text"].lower() for m in data4["used_memories"])

    # Analytics reflects real DB counts
    analytics = client.get("/api/analytics", headers=headers)
    assert analytics.status_code == 200
    a_data = analytics.json()
    assert a_data["total_conversations"] == 2
    assert a_data["total_feedback"] == 1
    assert a_data["total_memories"] >= 3


def test_interview_and_technologies_context(test_db_and_client):
    _, client = test_db_and_client
    reg = client.post(
        "/api/auth/register",
        json={"username": "srikhar", "email": "srikhar@example.com", "password": "password123"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    c1 = client.post(
        "/api/chat",
        json={"message": "hi my name is srikhar"},
        headers=headers,
    ).json()
    assert any("srikhar" in m["memory_text"].lower() for m in c1["extracted_memories"])

    c2 = client.post(
        "/api/chat",
        json={
            "conversation_id": c1["conversation"]["id"],
            "message": "actually i have an interview on the role of backend dev so give me the preparation",
        },
        headers=headers,
    ).json()
    assert "backend developer interview preparation" in c2["assistant_message"]["content"].lower()
    assert any("backend" in m["memory_text"].lower() for m in c2["extracted_memories"])

    c3 = client.post(
        "/api/chat",
        json={
            "conversation_id": c1["conversation"]["id"],
            "message": "what technologies i want to learn",
        },
        headers=headers,
    ).json()
    assert "fastapi" in c3["assistant_message"]["content"].lower()
    assert "postgresql" in c3["assistant_message"]["content"].lower()

    c4 = client.post(
        "/api/chat",
        json={
            "conversation_id": c1["conversation"]["id"],
            "message": "top interview questions",
        },
        headers=headers,
    ).json()
    assert "top backend developer interview questions" in c4["assistant_message"]["content"].lower()
    assert "n+1 query" in c4["assistant_message"]["content"].lower()

    # Switching role to Data Analyst in a new chat overrides older backend memories
    c5 = client.post(
        "/api/chat",
        json={
            "message": "hey My name is srikhar.i am a final year student i have an interview on the role of data analyst so give me the preparation and what skills i want to study and also give me the interview questions",
        },
        headers=headers,
    ).json()
    reply5 = c5["assistant_message"]["content"].lower()
    assert "data analyst interview preparation plan" in reply5
    assert "key skills & technologies to study (data analyst)" in reply5
    assert "top data analyst interview questions" in reply5
    assert "power bi" in reply5
    assert "10." in reply5

    # Non-tech role (HR) and custom dynamic role (Supply Chain Coordinator) both return 10+ questions
    c6 = client.post(
        "/api/chat",
        json={
            "message": "I have an interview for HR role so give me preparation, skills to study, and interview questions",
        },
        headers=headers,
    ).json()
    reply6 = c6["assistant_message"]["content"].lower()
    assert "hr / talent acquisition specialist" in reply6
    assert "10." in reply6

    c7 = client.post(
        "/api/chat",
        json={
            "message": "I have an interview on the role of supply chain coordinator so give me preparation and interview questions",
        },
        headers=headers,
    ).json()
    reply7 = c7["assistant_message"]["content"].lower()
    assert "supply chain / logistics / procurement specialist" in reply7
    assert "10." in reply7

    c8 = client.post(
        "/api/chat",
        json={
            "message": "I have an interview on the role of marine biologist so give me preparation and interview questions",
        },
        headers=headers,
    ).json()
    reply8 = c8["assistant_message"]["content"].lower()
    assert "marine biologist" in reply8
    assert "10." in reply8

    # HR Round behavioral questions + direct HR question answering
    c9 = client.post(
        "/api/chat",
        json={"message": "give me hr questions"},
        headers=headers,
    ).json()
    reply9 = c9["assistant_message"]["content"].lower()
    assert "hr round & behavioral interview" in reply9
    assert "tell me about yourself" in reply9
    assert "12." in reply9

    c10 = client.post(
        "/api/chat",
        json={"message": "how to answer tell me about yourself"},
        headers=headers,
    ).json()
    assert "srikhar" in c10["assistant_message"]["content"].lower()

    # Outside domains: Mechanical Engineering, Nursing, Legal (all divided level-wise)
    for prompt, expected in [
        ("I have an interview for mechanical engineer so give me preparation, skills, and interview questions", "solidworks"),
        ("I have an interview for nursing role so give me interview questions", "sbar"),
        ("I have an interview on the role of lawyer so give me preparation and questions", "irac"),
    ]:
        res = client.post("/api/chat", json={"message": prompt}, headers=headers).json()
        text = res["assistant_message"]["content"].lower()
        assert expected in text
        assert "level 1: easy" in text
        assert "level 2: medium" in text
        assert "level 3: hard" in text
        assert "10." in text


def test_edit_query_level_filtering_and_file_uploads(test_db_and_client):
    _, client = test_db_and_client
    reg = client.post(
        "/api/auth/register",
        json={"username": "file_tester", "email": "files@example.com", "password": "password123"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Upload resume text file & photo
    resume_bytes = b"Education: Final-year CS Student\nSkills: Python, FastAPI, SQL\nProjects: MemoMind AI"
    up_resume = client.post(
        "/api/files/upload",
        files={"file": ("srikhar_resume.txt", resume_bytes, "text/plain")},
        headers=headers,
    )
    assert up_resume.status_code == 201
    resume_data = up_resume.json()
    assert resume_data["file_kind"] == "resume"
    assert resume_data["has_extracted_text"] is True

    png_header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    up_img = client.post(
        "/api/files/upload",
        files={"file": ("profile_photo.png", png_header, "image/png")},
        headers=headers,
    )
    assert up_img.status_code == 201
    assert up_img.json()["file_kind"] == "image"

    # List & Download
    files_list = client.get("/api/files", headers=headers).json()
    assert len(files_list) == 2
    dl = client.get(f"/api/files/{resume_data['id']}/download", params={"token": token})
    assert dl.status_code == 200 and b"FastAPI" in dl.content

    # 2. Send chat with attached resume
    chat = client.post(
        "/api/chat",
        json={
            "message": "Review my resume",
            "attachment_ids": [resume_data["id"]],
        },
        headers=headers,
    )
    assert chat.status_code == 200
    chat_data = chat.json()
    assert len(chat_data["user_message"]["attachments"]) == 1
    assert "resume analysis:" in chat_data["assistant_message"]["content"].lower()
    assert "memomind ai" in chat_data["assistant_message"]["content"].lower()

    # Follow-up asking specifically about resume projects extracts actual Projects section
    proj_chat = client.post(
        "/api/chat",
        json={
            "message": "this is my resume explain me about my projects",
            "attachment_ids": [resume_data["id"]],
        },
        headers=headers,
    )
    assert proj_chat.status_code == 200
    proj_reply = proj_chat.json()["assistant_message"]["content"].lower()
    assert "projects extracted from srikhar_resume.txt" in proj_reply
    assert "memomind ai" in proj_reply

    # 3. Edit user query to ask for hard backend interview questions -> regenerates cleanly
    edited = client.put(
        f"/api/chat/messages/{chat_data['user_message']['id']}",
        json={"message": "Give me hard backend interview questions"},
        headers=headers,
    )
    assert edited.status_code == 200
    ed_data = edited.json()
    assert "level 3: hard" in ed_data["assistant_message"]["content"].lower()
    assert "level 1: easy" not in ed_data["assistant_message"]["content"].lower()

    # Verify stale message was replaced (conversation now has exactly 2 messages)
    conv_detail = client.get(
        f"/api/conversations/{chat_data['conversation']['id']}", headers=headers
    ).json()
    assert len(conv_detail["messages"]) == 2

    # 4. Delete uploaded file
    del_res = client.delete(f"/api/files/{resume_data['id']}", headers=headers)
    assert del_res.status_code == 204

    # 5. Topic & referenced-question explanations
    da_q = client.post(
        "/api/chat",
        json={"message": "Give me data analyst interview questions"},
        headers=headers,
    ).json()
    explain_q2 = client.post(
        "/api/chat",
        json={
            "conversation_id": da_q["conversation"]["id"],
            "message": "explain me question 2",
        },
        headers=headers,
    ).json()
    assert "where" in explain_q2["assistant_message"]["content"].lower()
    assert "having" in explain_q2["assistant_message"]["content"].lower()

    explain_wf = client.post(
        "/api/chat",
        json={"message": "explain me window functions"},
        headers=headers,
    ).json()
    assert "dense_rank" in explain_wf["assistant_message"]["content"].lower()

    explain_bi = client.post(
        "/api/chat",
        json={"message": "explain me power bi"},
        headers=headers,
    ).json()
    assert "dax" in explain_bi["assistant_message"]["content"].lower()
