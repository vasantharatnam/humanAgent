from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# --- Help Requests ---

class HelpRequestCreate(BaseModel):
    caller_phone: Optional[str] = None
    room_name: Optional[str] = None
    caller_query: str
    conversation_context: Optional[str] = None  # JSON string of recent turns
    timeout_seconds: int = Field(default=120, ge=10, le=600)


class HelpRequestResponse(BaseModel):
    id: str
    status: str
    caller_phone: Optional[str]
    room_name: Optional[str]
    caller_query: str
    conversation_context: Optional[str]
    supervisor_response: Optional[str]
    created_at: str
    resolved_at: Optional[str]
    timeout_seconds: int
    auto_learned: bool


class SupervisorRespond(BaseModel):
    response: str
    add_to_knowledge_base: bool = True


class HelpRequestStats(BaseModel):
    pending: int
    resolved: int
    unresolved: int
    total: int


# --- Knowledge Base ---

class KnowledgeEntryCreate(BaseModel):
    question: str
    answer: str
    source: str = "manual"


class KnowledgeEntryUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None


class KnowledgeEntryResponse(BaseModel):
    id: str
    question: str
    answer: str
    source: str
    source_request_id: Optional[str]
    created_at: str
    updated_at: str
    usage_count: int


# --- Caller Followups ---

class CallerFollowupResponse(BaseModel):
    id: str
    help_request_id: str
    message: str
    delivered_at: str
    delivery_channel: str


# --- WebSocket Events ---

class WSEvent(BaseModel):
    type: str  # new_request, request_resolved, request_expired, kb_updated
    data: dict
