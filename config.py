"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    lehmus_api_key: str
    lehmus_base_url: str
    lehmus_model: str


def load_settings() -> Settings:
    """Load and validate settings required to connect to Lehmus."""
    api_key = os.getenv("LEHMUS_API_KEY", "").strip()
    base_url = os.getenv(
        "LEHMUS_BASE_URL",
        "https://api.lehmus-ai.oulu.fi/v1",
    ).strip().rstrip("/")
    model = os.getenv("LEHMUS_MODEL", "").strip()

    missing = []
    if not api_key:
        missing.append("LEHMUS_API_KEY")
    if not model:
        missing.append("LEHMUS_MODEL")

    if missing:
        names = ", ".join(missing)
        raise RuntimeError(
            f"Missing required environment variable(s): {names}. "
            "Copy .env.example to .env and configure it."
        )

    return Settings(
        lehmus_api_key=api_key,
        lehmus_base_url=base_url,
        lehmus_model=model,
    )
