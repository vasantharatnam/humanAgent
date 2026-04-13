import os
from pathlib import Path

DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/salon.db")
HELP_REQUEST_TIMEOUT = int(os.getenv("HELP_REQUEST_TIMEOUT", "120"))
TIMEOUT_CHECK_INTERVAL = 10  # seconds between timeout sweeps
CORS_ORIGINS = ["http://localhost:3000", "http://localhost:3001"]
