"""HTTP client for communicating with the supervisor backend."""

import httpx

from .config import BACKEND_URL


async def search_knowledge(query: str) -> list[dict]:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BACKEND_URL}/api/knowledge/search",
            params={"q": query},
            timeout=5.0,
        )
        resp.raise_for_status()
        return resp.json()


async def create_help_request(
    question: str,
    conversation_context: str | None = None,
    caller_phone: str | None = None,
    room_name: str | None = None,
) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{BACKEND_URL}/api/help-requests",
            json={
                "caller_query": question,
                "conversation_context": conversation_context,
                "caller_phone": caller_phone,
                "room_name": room_name,
            },
            timeout=5.0,
        )
        resp.raise_for_status()
        return resp.json()


async def get_help_request(request_id: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BACKEND_URL}/api/help-requests/{request_id}",
            timeout=5.0,
        )
        resp.raise_for_status()
        return resp.json()
