# LLM-Backer

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/LLM-Groq%20Llama%203.3%2070B-F55036)](https://groq.com/)
[![Supabase](https://img.shields.io/badge/DB-Supabase%20PostgreSQL-3ECF8E?logo=supabase&logoColor=white)](https://supabase.com/)
[![Live](https://img.shields.io/badge/Live-llm--backer.leapcell.app-brightgreen)](https://llm-backer.leapcell.app/)

A FastAPI backend for stateful LLM conversations over WebSocket. Each session is logged to Supabase PostgreSQL — messages, tool calls, and responses — and a post-session summarization job runs automatically when the user disconnects.

**Live:** [llm-backer.leapcell.app](https://llm-backer.leapcell.app/) (small-scale deployment; runs locally without issue)

---

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    Frontend (index.html)                        │
│  WebSocket client, session init, streaming message display     │
└───────────────────────────┬────────────────────────────────────┘
                            │ WebSocket /ws/session/{id}
                            ▼
┌────────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (main.py)                      │
│  Session lifecycle, message routing, tool orchestration         │
│       │                                        │               │
│       ▼                                        ▼               │
│  LLM Service (llm_service.py)       Database Service           │
│  Groq API, Llama 3.3 70B,           Supabase PostgreSQL        │
│  streaming, tool schemas            event logging, sessions     │
│       │                                        │               │
│       ▼                                        │               │
│  Tool Registry (tools.py)                      │               │
│  get_time(), system_info(),                     │               │
│  extensible custom tools                        │               │
└───────────────────────────┬────────────────────┘               │
                            │ Background task (on disconnect)     │
                            ▼                                     │
                   Post-Session Processor                         │
                   (post_session.py)                              │
                   Fetch history → LLM summary →                  │
                   extract topics → store in summaries table      │
```

**Message flow:**
1. User message → WebSocket → logged to `events` table
2. In-memory context updated → Groq called with streaming
3. Tool calls detected → executed async → results fed back
4. Response streamed token-by-token to client
5. Session disconnect → background job generates summary → stored in `summaries`

---

## Database Schema

```sql
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    session_id TEXT UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(session_id),
    event_type TEXT NOT NULL,  -- 'user_message' | 'ai_response' | 'tool_call'
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE summaries (
    id SERIAL PRIMARY KEY,
    session_id TEXT UNIQUE NOT NULL REFERENCES sessions(session_id),
    summary_text TEXT NOT NULL,
    metadata JSONB,  -- {key_topics: [...], action_items: [...]}
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Full schema: `setup_db.sql`

---

## Setup

```bash
git clone https://github.com/pranavsinghpatil/LLM-Backer.git
cd LLM-Backer

python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env
# Edit .env — add GROQ_API_KEY, SUPABASE_URL, SUPABASE_KEY
```

For database setup: run `setup_db.sql` against your Supabase project, or see `README_LOCAL_SETUP.md` for step-by-step instructions.

---

## Running

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`. The frontend is served from `frontend/index.html`.

---

## Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, Uvicorn, WebSockets |
| LLM | Groq (Llama 3.3 70B), function calling |
| Database | Supabase PostgreSQL |
| Frontend | Vanilla HTML/CSS/JS (no framework) |

---

## Project Structure

```
app/
  core/config.py          environment configuration
  services/
    database.py           Supabase service layer
    llm_service.py        Groq LLM integration, streaming
    tools.py              tool registry (get_time, system_info)
    post_session.py       background summarization job
  main.py                 FastAPI application, WebSocket handlers
frontend/index.html       single-page client
tests/test_main.py        pytest suite
setup_db.sql              database schema
```

---

## Tests

```bash
pytest tests/ -v
```

Covers: database connection, session creation, event logging, LLM service init, tool registration.

---

## Configuration

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | Yes | Groq API key |
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_KEY` | Yes | Supabase anon or service key |

LLM model and streaming settings are configurable in `app/services/llm_service.py`.

---

## Deployment

Deployed on Leapcell using:
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Docker option:
```bash
docker build -t llm-backer .
docker run -p 8000:8000 --env-file .env llm-backer
```

---

## Limitations

- No authentication — session IDs are UUIDs generated client-side; there is no user login.
- The frontend is a single HTML file. It is served directly by FastAPI, not a build system.
- Supabase is required for persistence; the app has no local fallback storage.
- Context management uses simple in-memory concatenation with no semantic pruning — long conversations will eventually hit the model's token limit.
