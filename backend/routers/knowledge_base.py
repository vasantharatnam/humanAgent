from fastapi import APIRouter, HTTPException

from backend.models import (
    KnowledgeEntryCreate,
    KnowledgeEntryResponse,
    KnowledgeEntryUpdate,
)
from backend.services import knowledge_service
from backend.ws_manager import ws_manager

router = APIRouter(prefix="/api/knowledge", tags=["knowledge-base"])


@router.get("/search", response_model=list[KnowledgeEntryResponse])
async def search(q: str):
    results = await knowledge_service.search_knowledge(q)
    # Increment usage count for each result served
    for entry in results:
        await knowledge_service.increment_usage(entry.id)
    return results


@router.get("", response_model=list[KnowledgeEntryResponse])
async def list_entries(source: str | None = None):
    return await knowledge_service.list_knowledge(source)


@router.post("", response_model=KnowledgeEntryResponse)
async def create_entry(data: KnowledgeEntryCreate):
    entry = await knowledge_service.create_knowledge_entry(data)
    await ws_manager.broadcast("kb_updated", entry.model_dump())
    return entry


@router.get("/{entry_id}", response_model=KnowledgeEntryResponse)
async def get_entry(entry_id: str):
    entry = await knowledge_service.get_knowledge_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    return entry


@router.put("/{entry_id}", response_model=KnowledgeEntryResponse)
async def update_entry(entry_id: str, data: KnowledgeEntryUpdate):
    entry = await knowledge_service.update_knowledge_entry(entry_id, data)
    if not entry:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    await ws_manager.broadcast("kb_updated", entry.model_dump())
    return entry


@router.delete("/{entry_id}")
async def delete_entry(entry_id: str):
    deleted = await knowledge_service.delete_knowledge_entry(entry_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    return {"detail": "Deleted"}
