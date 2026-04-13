from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.ws_manager import ws_manager

router = APIRouter()


@router.websocket("/ws/supervisor")
async def supervisor_ws(ws: WebSocket):
    await ws_manager.connect(ws)
    try:
        while True:
            # Keep connection alive; client can send pings
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)
