import os

from dotenv import load_dotenv

load_dotenv()


def _bool(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


TG_TOKEN = os.getenv("TG_TOKEN", "")

ADMIN_ID = [
    int(x)
    for x in os.getenv("ADMIN_ID", "").split(",")
    if x.strip().lstrip("-").isdigit()
]

IS_PROD = _bool("IS_PROD")

API_URL = os.getenv("API_URL", "http://music-api:8000" if IS_PROD else "http://localhost:8000")

BOT_USERNAME = os.getenv("BOT_USERNAME", "music_bot")

YOOKASSA_ID = os.getenv("YOOKASSA_ID", "")
YOOKASSA_TOKEN = os.getenv("YOOKASSA_TOKEN", "")

ACCESS_TOKEN = os.getenv("API_ACCESS_TOKEN", "token")
