"""Salon receptionist voice agent using LiveKit Agents SDK v1."""

import asyncio
import logging

from livekit import agents
from livekit.agents import AgentSession, Agent, AgentServer

from .config import SYSTEM_PROMPT, POLL_INTERVAL
from .tools import lookup_knowledge_base, request_help, get_pending_request_id
from .help_client import get_help_request

logger = logging.getLogger("salon-agent")


class SalonReceptionist(Agent):
    """GlowUp Salon AI receptionist — Bella."""

    def __init__(self) -> None:
        super().__init__(
            instructions=SYSTEM_PROMPT,
            tools=[lookup_knowledge_base, request_help],
        )


server = AgentServer()


@server.rtc_session(agent_name="salon-receptionist")
async def salon_entrypoint(ctx: agents.JobContext):
    """LiveKit agent entrypoint — runs per-room."""
    logger.info(f"Connecting to room: {ctx.room.name}")

    session = AgentSession(
        stt="deepgram/nova-3",
        llm="openai/gpt-4o-mini",
        tts="cartesia/sonic",
    )

    agent = SalonReceptionist()

    await session.start(
        room=ctx.room,
        agent=agent,
    )

    # Initial greeting
    await session.generate_reply(
        instructions="Greet the caller warmly. Introduce yourself as Bella from GlowUp Salon and Spa and ask how you can help."
    )

    # Background task: poll backend directly for supervisor responses
    async def poll_supervisor_responses():
        while True:
            request_id = get_pending_request_id()
            if request_id:
                try:
                    result = await get_help_request(request_id)
                    status = result["status"]
                    if status == "resolved":
                        answer = result["supervisor_response"]
                        logger.info(f"Got supervisor response for {request_id[:8]}: {answer}")
                        from .tools import clear_pending_request
                        clear_pending_request()
                        await session.generate_reply(
                            instructions=f"You just heard back from your manager. Here is what they said: '{answer}'. "
                            "If this is an answer, relay it to the caller naturally. "
                            "If this is an instruction (like asking the caller something), follow it naturally as Bella would."
                        )
                    elif status == "unresolved":
                        logger.info(f"Request {request_id[:8]} expired/dismissed")
                        from .tools import clear_pending_request
                        clear_pending_request()
                        await session.generate_reply(
                            instructions="Your manager couldn't find an answer right now. Apologize to the caller and offer to take their number so someone can call them back."
                        )
                except Exception as e:
                    logger.error(f"Poll error: {e}")
            await asyncio.sleep(POLL_INTERVAL)

    asyncio.create_task(poll_supervisor_responses())
    logger.info("Salon agent running.")
