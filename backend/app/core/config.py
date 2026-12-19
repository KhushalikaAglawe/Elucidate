import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "Elucidate")

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./elucidate.db"
)