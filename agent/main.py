"""LiveKit Agent entrypoint."""

import logging
from dotenv import load_dotenv

load_dotenv(".env.local")
load_dotenv(".env.example")  # fallback

from livekit.agents import cli

from .salon_agent import server

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    cli.run_app(server)
