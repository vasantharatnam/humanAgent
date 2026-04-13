import aiosqlite
from pathlib import Path

from backend.config import DATABASE_PATH

_db: aiosqlite.Connection | None = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS help_requests (
    id TEXT PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'pending',
    caller_phone TEXT,
    room_name TEXT,
    caller_query TEXT NOT NULL,
    conversation_context TEXT,
    supervisor_response TEXT,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    timeout_seconds INTEGER DEFAULT 120,
    auto_learned INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_help_requests_status ON help_requests(status);

CREATE TABLE IF NOT EXISTS knowledge_base (
    id TEXT PRIMARY KEY,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'manual',
    source_request_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    usage_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS caller_followups (
    id TEXT PRIMARY KEY,
    help_request_id TEXT NOT NULL,
    message TEXT NOT NULL,
    delivered_at TEXT NOT NULL,
    delivery_channel TEXT DEFAULT 'sms_simulated',
    FOREIGN KEY (help_request_id) REFERENCES help_requests(id)
);
"""


async def get_db() -> aiosqlite.Connection:
    global _db
    if _db is None:
        db_path = Path(DATABASE_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        _db = await aiosqlite.connect(str(db_path))
        _db.row_factory = aiosqlite.Row
        await _db.executescript(SCHEMA)
        await _db.commit()
    return _db


async def close_db():
    global _db
    if _db is not None:
        await _db.close()
        _db = None
