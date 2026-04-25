import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан")

# Render автоматически предоставляет DATABASE_URL для PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///deadlines.db")  # fallback для локальной разработки
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

WEBAPP_URL = os.getenv("WEBAPP_URL", "https://your-render-app.onrender.com/webapp/calendar.html")
PORT = int(os.environ.get("PORT", 8443))
TIMEZONE = "Europe/Moscow"