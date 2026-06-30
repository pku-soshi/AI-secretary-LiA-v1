"""Application configuration module.

This file centralizes environment variable loading.
Keeping configuration in one place makes the app easier to maintain.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env in the project root.
# Path(__file__) = backend/config.py
# parents[1] = project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    """Simple settings class for values used across the app."""

    # OpenRouter API key. This must be set in .env.
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")

    # OpenRouter uses an OpenAI-compatible API endpoint.
    OPENAI_BASE_URL: str = os.getenv(
        "OPENAI_BASE_URL",
        "https://openrouter.ai/api/v1",
    )

    # You can change this model in .env without editing the code.
    # Free model availability can change, so update this if OpenRouter returns an error.
    OPENAI_MODEL: str = os.getenv(
        "OPENAI_MODEL",
        "openai/gpt-oss-20b:free",
    )

    # SQLite database path. The default stores the DB in data/lia.db.
    DATABASE_PATH: str = os.getenv(
        "DATABASE_PATH",
        str(PROJECT_ROOT / "data" / "lia.db"),
    )

    # Backend URL used by the Streamlit frontend.
    BACKEND_URL: str = os.getenv(
        "BACKEND_URL",
        "http://localhost:8000",
    )

    # Optional values recommended by OpenRouter for ranking/analytics.
    APP_NAME: str = os.getenv("APP_NAME", "LiA Personal AI Secretary")
    APP_URL: str = os.getenv("APP_URL", "http://localhost")


settings = Settings()
