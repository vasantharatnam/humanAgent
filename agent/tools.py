"""LiveKit function tools for the salon agent."""

import json
import logging

from livekit.agents import function_tool, RunContext

from .help_client import search_knowledge, create_help_request

logger = logging.getLogger("salon-agent")

# Tracks the current pending help request ID
_pending_request_id: str | None = None


def get_pending_request_id() -> str | None:
    """Return the current pending request ID (if any)."""
    return _pending_request_id


def clear_pending_request():
    """Clear the pending request after it's been handled."""
    global _pending_request_id
    _pending_request_id = None


@function_tool()
async def lookup_knowledge_base(context: RunContext, question: str) -> str:
    """Search the salon knowledge base for answers to customer questions.
    Use this FIRST before escalating to a human supervisor.

    Args:
        question: The customer's question to look up.
    """
    logger.info(f"KB lookup: {question}")
    try:
        results = await search_knowledge(question)
        if results:
            best = results[0]
            return f"Found answer: {best['answer']}"
        return "No matching answer found in the knowledge base."
    except Exception as e:
        logger.error(f"KB search failed: {e}")
        return "I couldn't search the knowledge base right now."


@function_tool()
async def request_help(
    context: RunContext,
    question: str,
    conversation_summary: str = "",
) -> str:
    """Escalate a question to the human supervisor when the knowledge base
    doesn't have the answer. The supervisor will be notified and can respond.
    Tell the caller you're checking with your manager.

    Args:
        question: The question to escalate to the supervisor.
        conversation_summary: Brief summary of the conversation so far.
    """
    global _pending_request_id
    logger.info(f"Help request: {question}")
    try:
        ctx = json.dumps({"summary": conversation_summary}) if conversation_summary else None
        result = await create_help_request(
            question=question,
            conversation_context=ctx,
        )
        _pending_request_id = result["id"]
        logger.info(f"Created help request: {_pending_request_id}")

        return (
            "I've sent this question to my manager. "
            "I'll let you know as soon as I hear back! "
            "In the meantime, is there anything else I can help you with?"
        )
    except Exception as e:
        logger.error(f"Help request failed: {e}")
        return "I'm having trouble reaching my manager. Could you call back in a few minutes?"
