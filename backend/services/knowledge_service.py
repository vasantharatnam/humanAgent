import uuid
from datetime import datetime, timezone

from backend.database import get_db
from backend.models import (
    KnowledgeEntryCreate,
    KnowledgeEntryResponse,
    KnowledgeEntryUpdate,
)


def _row_to_response(row) -> KnowledgeEntryResponse:
    return KnowledgeEntryResponse(
        id=row["id"],
        question=row["question"],
        answer=row["answer"],
        source=row["source"],
        source_request_id=row["source_request_id"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        usage_count=row["usage_count"],
    )


async def search_knowledge(query: str) -> list[KnowledgeEntryResponse]:
    """Search KB using word-level LIKE matching. Any word match counts."""
    db = await get_db()
    # Split query into words and match any of them (more forgiving than exact phrase)
    words = [w.strip() for w in query.split() if len(w.strip()) > 2]
    if not words:
        words = [query.strip()]

    conditions = []
    params = []
    for word in words:
        term = f"%{word}%"
        conditions.append("(question LIKE ? OR answer LIKE ?)")
        params.extend([term, term])

    where_clause = " OR ".join(conditions)
    cursor = await db.execute(
        f"""SELECT *, (
                {' + '.join(f"(CASE WHEN question LIKE ? OR answer LIKE ? THEN 1 ELSE 0 END)" for _ in words)}
            ) as match_score
            FROM knowledge_base
            WHERE {where_clause}
            ORDER BY match_score DESC, usage_count DESC
            LIMIT 5""",
        params + params,  # params for match_score subqueries + params for WHERE
    )
    rows = await cursor.fetchall()
    return [_row_to_response(r) for r in rows]


async def list_knowledge(source: str | None = None) -> list[KnowledgeEntryResponse]:
    db = await get_db()
    if source:
        cursor = await db.execute(
            "SELECT * FROM knowledge_base WHERE source = ? ORDER BY created_at DESC",
            (source,),
        )
    else:
        cursor = await db.execute(
            "SELECT * FROM knowledge_base ORDER BY created_at DESC"
        )
    rows = await cursor.fetchall()
    return [_row_to_response(r) for r in rows]


async def create_knowledge_entry(
    data: KnowledgeEntryCreate, source_request_id: str | None = None
) -> KnowledgeEntryResponse:
    db = await get_db()
    entry_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    await db.execute(
        """INSERT INTO knowledge_base
           (id, question, answer, source, source_request_id, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (entry_id, data.question, data.answer, data.source, source_request_id, now, now),
    )
    await db.commit()
    return await get_knowledge_entry(entry_id)


async def get_knowledge_entry(entry_id: str) -> KnowledgeEntryResponse | None:
    db = await get_db()
    cursor = await db.execute("SELECT * FROM knowledge_base WHERE id = ?", (entry_id,))
    row = await cursor.fetchone()
    return _row_to_response(row) if row else None


async def update_knowledge_entry(
    entry_id: str, data: KnowledgeEntryUpdate
) -> KnowledgeEntryResponse | None:
    db = await get_db()
    now = datetime.now(timezone.utc).isoformat()

    updates = []
    params = []
    if data.question is not None:
        updates.append("question = ?")
        params.append(data.question)
    if data.answer is not None:
        updates.append("answer = ?")
        params.append(data.answer)

    if not updates:
        return await get_knowledge_entry(entry_id)

    updates.append("updated_at = ?")
    params.append(now)
    params.append(entry_id)

    await db.execute(
        f"UPDATE knowledge_base SET {', '.join(updates)} WHERE id = ?", params
    )
    await db.commit()
    return await get_knowledge_entry(entry_id)


async def delete_knowledge_entry(entry_id: str) -> bool:
    db = await get_db()
    cursor = await db.execute("DELETE FROM knowledge_base WHERE id = ?", (entry_id,))
    await db.commit()
    return cursor.rowcount > 0


async def increment_usage(entry_id: str):
    db = await get_db()
    await db.execute(
        "UPDATE knowledge_base SET usage_count = usage_count + 1 WHERE id = ?",
        (entry_id,),
    )
    await db.commit()
