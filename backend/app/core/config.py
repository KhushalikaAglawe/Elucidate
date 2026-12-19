from pathlib import Path
from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"

settings = dotenv_values(ENV_FILE)

APP_NAME = settings.get("APP_NAME") or "Elucidate"
APP_VERSION = settings.get("APP_VERSION") or "0.1.0"

DATABASE_URL = (
    settings.get("DATABASE_URL")
    or "sqlite:///./elucidate.db"
)

LLM_PROVIDER = "groq"

GROQ_API_KEY = settings.get("GROQ_API_KEY")

GROQ_MODEL = (
    settings.get("GROQ_MODEL")
    or "openai/gpt-oss-20b"
)
