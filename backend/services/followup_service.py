import uuid
from datetime import datetime, timezone

from backend.database import get_db


async def create_followup(
    help_request_id: str,
    message: str,
    channel: str = "sms_simulated",
) -> dict:
    """Record a follow-up message to the caller. Currently simulated via console log."""
    db = await get_db()
    followup_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    await db.execute(
        """INSERT INTO caller_followups
           (id, help_request_id, message, delivered_at, delivery_channel)
           VALUES (?, ?, ?, ?, ?)""",
        (followup_id, help_request_id, message, now, channel),
    )
    await db.commit()

    # Simulated delivery
    print(f"\n{'='*60}")
    print(f"FOLLOW-UP MESSAGE to caller (request {help_request_id[:8]}...)")
    print(f"Channel: {channel}")
    print(f"Message: {message}")
    print(f"{'='*60}\n")

    return {
        "id": followup_id,
        "help_request_id": help_request_id,
        "message": message,
        "delivered_at": now,
        "delivery_channel": channel,
    }
