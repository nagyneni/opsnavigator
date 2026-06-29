from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
CHROMA_DIR = ROOT_DIR / "backend" / ".chroma"

load_dotenv(ROOT_DIR / "backend" / ".env")


class Settings:
    app_name = "OpsNavigator API"
    cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    openai_api_key = os.getenv("OPENAI_API_KEY", "")
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    openai_embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    use_openai = os.getenv("USE_OPENAI", "auto").lower()
    data_dir = Path(os.getenv("OPSNAVIGATOR_DATA_DIR", DATA_DIR))
    chroma_dir = Path(os.getenv("CHROMA_DB_DIR", CHROMA_DIR))


settings = Settings()
