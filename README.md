# Human-in-the-Loop AI Supervisor

A voice AI receptionist for **GlowUp Salon & Spa** that escalates unknown questions to a human supervisor, follows up with callers, and learns from supervisor answers.

## Architecture

```
Caller (phone) ──> LiveKit Voice Agent (Bella)
                        │
                        ├── lookup_knowledge_base() ──> Backend API ──> SQLite KB
                        │
                        └── request_help() ──> Backend API ──> WebSocket ──> Dashboard
                                                   │                            │
                                                   │         Supervisor responds │
                                                   │<───────────────────────────-┘
                                                   │
                                                   ├── Updates KB (auto-learn)
                                                   ├── Creates follow-up record
                                                   └── Agent polls & relays answer
```

**Three components:**

| Component | Tech | Port |
|-----------|------|------|
| Backend API | FastAPI + SQLite | 8000 |
| Voice Agent | LiveKit Agents SDK | - |
| Dashboard | Next.js + shadcn/ui | 3000 |

## Quick Start

### 1. Backend

```bash
cd ml-voice-agent
python3 -m venv .venv && source .venv/bin/activate
pip install fastapi "uvicorn[standard]" aiosqlite pydantic httpx

# Seed the knowledge base
python scripts/seed_knowledge.py

# Start the server
uvicorn backend.main:app --reload --port 8000
```

### 2. Frontend Dashboard

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

### 3. Voice Agent (requires LiveKit credentials)

```bash
cp .env.example .env.local
# Fill in LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET

pip install "livekit-agents>=1.0.0" "livekit-plugins-openai>=1.0.0"
python agent/main.py dev
```

### 4. Demo (no LiveKit needed)

```bash
# With backend running:
python scripts/simulate_call.py        # Scenario 1: Olaplex products
python scripts/simulate_call.py 2      # Scenario 2: Pet policy
python scripts/simulate_call.py 3      # Scenario 3: Bridal packages
```

## How It Works

### The Learning Loop

1. **Caller asks unknown question** → Agent searches KB, finds nothing
2. **Agent escalates** → Creates help request via `POST /api/help-requests`
3. **Dashboard notifies** → WebSocket pushes `new_request` event to supervisor
4. **Supervisor responds** → Backend atomically resolves request + adds to KB
5. **Agent relays answer** → Polls for resolution, speaks answer to caller
6. **Next caller asks same question** → Agent finds it in KB, answers directly

### Key Design Decisions

- **UUIDs** for all IDs — distributed-safe, no sequential exposure
- **Service layer** separates business logic from HTTP handlers
- **`source_request_id`** on KB entries — every learned answer traces to its origin
- **Agent polls** (not WebSocket) for supervisor responses — simpler for demo, noted as scaling point
- **`conversation_context`** as JSON — gives supervisor full context without extra tables
- **Background timeout checker** — auto-expires stale requests after configurable timeout

## API Reference

### Help Requests

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/help-requests` | Create new request |
| `GET` | `/api/help-requests?status=pending` | List (filterable) |
| `GET` | `/api/help-requests/{id}` | Get single request |
| `POST` | `/api/help-requests/{id}/respond` | Supervisor responds |
| `POST` | `/api/help-requests/{id}/dismiss` | Mark unresolvable |
| `GET` | `/api/help-requests/stats` | Counts by status |

### Knowledge Base

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/knowledge/search?q=...` | Search KB |
| `GET` | `/api/knowledge` | List all entries |
| `POST` | `/api/knowledge` | Add entry |
| `PUT` | `/api/knowledge/{id}` | Update entry |
| `DELETE` | `/api/knowledge/{id}` | Delete entry |

### WebSocket

`ws://localhost:8000/ws/supervisor` — Events: `new_request`, `request_resolved`, `request_expired`, `kb_updated`

## Project Structure

```
ml-voice-agent/
├── agent/                  # LiveKit voice agent
│   ├── main.py             # Entrypoint
│   ├── salon_agent.py      # Agent session + greeting
│   ├── tools.py            # lookup_knowledge_base, request_help
│   ├── help_client.py      # HTTP client to backend
│   └── config.py           # System prompt, constants
│
├── backend/                # FastAPI server
│   ├── main.py             # App + lifespan
│   ├── database.py         # SQLite schema + connection
│   ├── models.py           # Pydantic schemas
│   ├── ws_manager.py       # WebSocket broadcast
│   ├── routers/            # API endpoints
│   └── services/           # Business logic
│
├── frontend/               # Next.js dashboard
│   └── src/
│       ├── app/            # Pages (dashboard, detail, history, KB)
│       ├── components/     # UI components
│       ├── hooks/          # useWebSocket, useRequests
│       └── lib/            # API client, types
│
└── scripts/                # Seed data, demo simulator
```

## Scaling Considerations

| Current (demo) | At scale |
|----------------|----------|
| SQLite | PostgreSQL + connection pooling |
| Agent polling (3s) | Redis pub/sub or WebSocket |
| Single process | Multi-worker + load balancer |
| In-memory WS manager | Redis-backed pub/sub |
| SQLite LIKE search | Vector embeddings + pgvector |
| Console log follow-ups | Twilio SMS integration |
