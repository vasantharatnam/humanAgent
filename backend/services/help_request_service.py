import uuid
from datetime import datetime, timezone

from backend.database import get_db
from backend.models import HelpRequestCreate, HelpRequestResponse


def _row_to_response(row) -> HelpRequestResponse:
    return HelpRequestResponse(
        id=row["id"],
        status=row["status"],
        caller_phone=row["caller_phone"],
        room_name=row["room_name"],
        caller_query=row["caller_query"],
        conversation_context=row["conversation_context"],
        supervisor_response=row["supervisor_response"],
        created_at=row["created_at"],
        resolved_at=row["resolved_at"],
        timeout_seconds=row["timeout_seconds"],
        auto_learned=bool(row["auto_learned"]),
    )


async def create_help_request(data: HelpRequestCreate) -> HelpRequestResponse:
    db = await get_db()
    request_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    await db.execute(
        """INSERT INTO help_requests
           (id, status, caller_phone, room_name, caller_query,
            conversation_context, created_at, timeout_seconds)
           VALUES (?, 'pending', ?, ?, ?, ?, ?, ?)""",
        (
            request_id,
            data.caller_phone,
            data.room_name,
            data.caller_query,
            data.conversation_context,
            now,
            data.timeout_seconds,
        ),
    )
    await db.commit()
    return await get_help_request(request_id)


async def get_help_request(request_id: str) -> HelpRequestResponse | None:
    db = await get_db()
    cursor = await db.execute("SELECT * FROM help_requests WHERE id = ?", (request_id,))
    row = await cursor.fetchone()
    return _row_to_response(row) if row else None


async def list_help_requests(status: str | None = None) -> list[HelpRequestResponse]:
    db = await get_db()
    if status:
        cursor = await db.execute(
            "SELECT * FROM help_requests WHERE status = ? ORDER BY created_at DESC",
            (status,),
        )
    else:
        cursor = await db.execute(
            "SELECT * FROM help_requests ORDER BY created_at DESC"
        )
    rows = await cursor.fetchall()
    return [_row_to_response(r) for r in rows]


async def resolve_help_request(
    request_id: str, response: str
) -> HelpRequestResponse | None:
    db = await get_db()
    now = datetime.now(timezone.utc).isoformat()
    await db.execute(
        """UPDATE help_requests
           SET status = 'resolved', supervisor_response = ?, resolved_at = ?
           WHERE id = ? AND status = 'pending'""",
        (response, now, request_id),
    )
    await db.commit()
    return await get_help_request(request_id)


async def dismiss_help_request(request_id: str) -> HelpRequestResponse | None:
    db = await get_db()
    now = datetime.now(timezone.utc).isoformat()
    await db.execute(
        """UPDATE help_requests
           SET status = 'unresolved', resolved_at = ?
           WHERE id = ? AND status = 'pending'""",
        (now, request_id),
    )
    await db.commit()
    return await get_help_request(request_id)


async def mark_auto_learned(request_id: str):
    db = await get_db()
    await db.execute(
        "UPDATE help_requests SET auto_learned = 1 WHERE id = ?", (request_id,)
    )
    await db.commit()


async def get_stats() -> dict:
    db = await get_db()
    counts = {"pending": 0, "resolved": 0, "unresolved": 0}
    cursor = await db.execute(
        "SELECT status, COUNT(*) as cnt FROM help_requests GROUP BY status"
    )
    for row in await cursor.fetchall():
        counts[row["status"]] = row["cnt"]
    counts["total"] = sum(counts.values())
    return counts
