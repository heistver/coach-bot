import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.environ["BOT_TOKEN"]
OPENROUTER_API_KEY: str = os.environ["OPENROUTER_API_KEY"]
OPENROUTER_MODEL: str = os.environ.get("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
MY_CHAT_ID: int = int(os.environ["MY_CHAT_ID"])
TIMEZONE: str = os.environ.get("TIMEZONE", "Europe/Moscow")
MORNING_HOUR: int = int(os.environ.get("MORNING_HOUR", "8"))
