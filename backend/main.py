import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import CORS_ORIGINS
from backend.database import close_db, get_db
from backend.routers import help_requests, knowledge_base, websocket
from backend.services.timeout_service import run_timeout_checker


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: init DB + start timeout checker
    await get_db()
    timeout_task = asyncio.create_task(run_timeout_checker())
    print("[backend] Started. Timeout checker running.")
    yield
    # Shutdown
    timeout_task.cancel()
    await close_db()


app = FastAPI(title="Salon AI Supervisor", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(help_requests.router)
app.include_router(knowledge_base.router)
app.include_router(websocket.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
