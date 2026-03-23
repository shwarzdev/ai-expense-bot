import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DB_PATH = os.getenv("DB_PATH", "expenses.db")

# who's allowed to use this bot - leave empty to allow everyone
# just a list of telegram user IDs
ALLOWED_USERS = os.getenv("ALLOWED_USERS", "")
ALLOWED_USER_IDS = [int(x.strip()) for x in ALLOWED_USERS.split(",") if x.strip()]

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not set in .env")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not set in .env")
