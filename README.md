# Self-Improving AI with Memory and Context (MemoMind AI)

A full-stack personal AI assistant that remembers previous conversations, extracts long-term user memories, retrieves relevant context using semantic vector search (FAISS + Sentence Transformers), and improves future responses through user feedback.

> **Important Note on Self-Improvement**: The underlying LLM weights are **not** retrained. Self-improvement is achieved through structured long-term memory extraction, feedback-driven preference updates, and semantic context retrieval.

## Tech Stack

- **Frontend**: React, Vite, JavaScript, Tailwind CSS, Axios, Lucide React
- **Backend**: Python, FastAPI, SQLAlchemy, Pydantic, PyJWT, bcrypt
- **AI & Search**: OpenAI API (with automatic local contextual fallback if no key is set), Sentence Transformers (`all-MiniLM-L6-v2`), FAISS (`IndexFlatIP`), NLP memory extraction
- **Database**: SQLite (`backend/data/app.db`) + per-user persistent FAISS indexes (`backend/data/faiss_indexes/`)

## Project Structure

```text
self-improving-ai/
├── .env.example
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── embeddings.py
│   │   ├── memory_retrieval.py
│   │   ├── memory_extractor.py
│   │   ├── feedback_service.py
│   │   ├── ai_service.py
│   │   ├── analytics_service.py
│   │   └── routers/
│   └── tests/
│       └── test_memory_and_retrieval.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
```

## Setup & Running Locally

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # On macOS/Linux: cp .env.example .env
```

(Optional) Edit `backend/.env` and set `OPENAI_API_KEY` to use OpenAI GPT models. If left unset, the backend uses its built-in local contextual generator while still running full NLP extraction, SentenceTransformer embeddings, and FAISS retrieval.

Start the backend:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Run backend tests:

```bash
pytest -v
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## Demo Screenshots

### 1. User Registration & Sign In
![Create Account](docs/screenshots/01-register.png)
![Sign In](docs/screenshots/02-login.png)

### 2. Memory Dashboard
![Memory Dashboard](docs/screenshots/03-memory-dashboard.png)

### 3. Context-Aware AI Chat & Right-Side Memory Panel
![Chat and Context Panel](docs/screenshots/04-chat-and-context-panel.jpg)
![Level-Wise Interview Questions and Answers](docs/screenshots/05-chat-level-wise-qa.jpg)

### 4. Analytics Dashboard
![Analytics Dashboard](docs/screenshots/06-analytics.png)

### 5. Settings & Self-Improvement Architecture
![Settings and Architecture](docs/screenshots/07-settings-architecture.png)

