from fastapi import APIRouter, HTTPException

from backend.models import (
    HelpRequestCreate,
    HelpRequestResponse,
    HelpRequestStats,
    KnowledgeEntryCreate,
    SupervisorRespond,
)
from backend.services import help_request_service, knowledge_service, followup_service
from backend.ws_manager import ws_manager

router = APIRouter(prefix="/api/help-requests", tags=["help-requests"])


@router.post("", response_model=HelpRequestResponse)
async def create_request(data: HelpRequestCreate):
    request = await help_request_service.create_help_request(data)
    await ws_manager.broadcast("new_request", request.model_dump())
    return request


@router.get("/stats", response_model=HelpRequestStats)
async def get_stats():
    return await help_request_service.get_stats()


@router.get("", response_model=list[HelpRequestResponse])
async def list_requests(status: str | None = None):
    return await help_request_service.list_help_requests(status)


@router.get("/{request_id}", response_model=HelpRequestResponse)
async def get_request(request_id: str):
    request = await help_request_service.get_help_request(request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Help request not found")
    return request


@router.post("/{request_id}/respond", response_model=HelpRequestResponse)
async def respond_to_request(request_id: str, data: SupervisorRespond):
    request = await help_request_service.get_help_request(request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Help request not found")
    if request.status != "pending":
        raise HTTPException(status_code=400, detail="Request is no longer pending")

    await help_request_service.resolve_help_request(request_id, data.response)

    # Auto-learn: add to knowledge base if requested
    if data.add_to_knowledge_base:
        kb_entry = await knowledge_service.create_knowledge_entry(
            KnowledgeEntryCreate(
                question=request.caller_query,
                answer=data.response,
                source="supervisor_learned",
            ),
            source_request_id=request_id,
        )
        await help_request_service.mark_auto_learned(request_id)
        await ws_manager.broadcast("kb_updated", kb_entry.model_dump())

    # Create follow-up record
    await followup_service.create_followup(
        help_request_id=request_id,
        message=f"Regarding your question: '{request.caller_query}' - {data.response}",
    )

    # Re-fetch after all updates
    resolved = await help_request_service.get_help_request(request_id)
    await ws_manager.broadcast("request_resolved", resolved.model_dump())
    return resolved


@router.post("/{request_id}/dismiss", response_model=HelpRequestResponse)
async def dismiss_request(request_id: str):
    request = await help_request_service.get_help_request(request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Help request not found")
    if request.status != "pending":
        raise HTTPException(status_code=400, detail="Request is no longer pending")

    dismissed = await help_request_service.dismiss_help_request(request_id)

    await followup_service.create_followup(
        help_request_id=request_id,
        message=f"We're sorry, we couldn't find an answer to: '{request.caller_query}'. Please call us back during business hours.",
    )

    await ws_manager.broadcast("request_expired", dismissed.model_dump())
    return dismissed
