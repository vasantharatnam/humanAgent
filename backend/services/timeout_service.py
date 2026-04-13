import asyncio
from datetime import datetime, timezone

from backend.config import TIMEOUT_CHECK_INTERVAL
from backend.database import get_db
from backend.ws_manager import ws_manager


async def run_timeout_checker():
    """Background task that expires stale pending help requests."""
    while True:
        try:
            await _expire_stale_requests()
        except Exception as e:
            print(f"[timeout_service] Error: {e}")
        await asyncio.sleep(TIMEOUT_CHECK_INTERVAL)


async def _expire_stale_requests():
    db = await get_db()
    now = datetime.now(timezone.utc)

    cursor = await db.execute(
        "SELECT id, caller_query, created_at, timeout_seconds FROM help_requests WHERE status = 'pending'"
    )
    rows = await cursor.fetchall()

    for row in rows:
        created = datetime.fromisoformat(row["created_at"])
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        elapsed = (now - created).total_seconds()

        if elapsed >= row["timeout_seconds"]:
            await db.execute(
                "UPDATE help_requests SET status = 'unresolved', resolved_at = ? WHERE id = ?",
                (now.isoformat(), row["id"]),
            )
            await db.commit()

            print(f"[timeout_service] Request {row['id'][:8]}... expired after {elapsed:.0f}s")

            await ws_manager.broadcast(
                "request_expired",
                {"id": row["id"], "caller_query": row["caller_query"]},
            )
