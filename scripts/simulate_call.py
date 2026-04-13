"""Simulate a caller asking the agent unknown questions.
Useful for demo: creates help requests directly via the backend API.
"""

import asyncio
import sys
from pathlib import Path

import httpx

BACKEND_URL = "http://localhost:8000"

SCENARIOS = [
    {
        "caller_phone": "+1-555-0101",
        "caller_query": "Do you carry Olaplex products?",
        "conversation_context": '{"summary": "Caller asked about hair products. Agent checked KB but found no info on Olaplex specifically."}',
    },
    {
        "caller_phone": "+1-555-0102",
        "caller_query": "Can I bring my dog to the salon?",
        "conversation_context": '{"summary": "Caller wants to know pet policy. Not in knowledge base."}',
    },
    {
        "caller_phone": "+1-555-0103",
        "caller_query": "Do you offer bridal packages?",
        "conversation_context": '{"summary": "Caller planning a wedding, asking about group bookings and bridal party services."}',
    },
]


async def simulate():
    scenario_index = 0
    if len(sys.argv) > 1:
        try:
            scenario_index = int(sys.argv[1]) - 1
        except ValueError:
            pass

    if scenario_index < 0 or scenario_index >= len(SCENARIOS):
        scenario_index = 0

    scenario = SCENARIOS[scenario_index]
    print(f"\nSimulating call from {scenario['caller_phone']}...")
    print(f"Question: {scenario['caller_query']}\n")

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{BACKEND_URL}/api/help-requests",
            json=scenario,
            timeout=5.0,
        )
        resp.raise_for_status()
        result = resp.json()
        print(f"Help request created: {result['id']}")
        print(f"Status: {result['status']}")
        print(f"\nOpen the dashboard at http://localhost:3000 to respond!")
        print(f"Or respond via API:")
        print(f'  curl -X POST {BACKEND_URL}/api/help-requests/{result["id"]}/respond \\')
        print(f'    -H "Content-Type: application/json" \\')
        print(f'    -d \'{{"response": "Yes, we carry Olaplex!", "add_to_knowledge_base": true}}\'')


if __name__ == "__main__":
    asyncio.run(simulate())
