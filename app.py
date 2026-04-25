import logging
import asyncio
import threading
from flask import Flask, request, jsonify
from telegram import Update, KeyboardButton, WebAppInfo, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import config
import database as db
from reminders import DeadlineReminder
from time_utils import parse_datetime_str

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Flask для вебхуков
flask_app = Flask(__name__)

# Telegram Application
telegram_app = Application.builder().token(config.BOT_TOKEN).build()

# ========= Обработчики Telegram =========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = ReplyKeyboardMarkup.from_button(
        KeyboardButton(
            text="📅 Открыть календарь",
            web_app=WebAppInfo(url=config.WEBAPP_URL)
        ),
        resize_keyboard=True
    )
    await update.message.reply_text(
        f"Привет, {user.first_name}! Нажми на кнопку, чтобы открыть календарь дедлайнов.",
        reply_markup=keyboard
    )

async def web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = update.effective_message.web_app_data.data
    try:
        data = json.loads(raw)
        user_id = update.effective_user.id
        if data.get("action") == "add":
            title = data["title"]
            desc = data.get("desc", "")
            datetime_str = data["datetime"]
            if "T" in datetime_str:
                date_part, time_part = datetime_str.split('T')
            else:
                date_part, time_part = datetime_str, "23:59"
            due_utc = parse_datetime_str(date_part, time_part)
            dl_id = db.add_deadline(user_id, title, desc, due_utc)
            if dl_id:
                await update.message.reply_text("✅ Дедлайн добавлен!")
            else:
                await update.message.reply_text("❌ Ошибка при добавлении.")
    except Exception as e:
        logger.error(f"Ошибка обработки WebApp данных: {e}")
        await update.message.reply_text("❌ Некорректные данные.")

# Flask маршруты
@flask_app.route(f'/{config.BOT_TOKEN}', methods=['POST'])
def webhook():
    update = Update.de_json(request.get_json(force=True), telegram_app.bot)
    asyncio.run_coroutine_threadsafe(telegram_app.process_update(update), asyncio.get_event_loop())
    return jsonify({'status': 'ok'})

@flask_app.route('/')
def index():
    return "Bot is running"

# ========= Запуск напоминаний в фоне =========
async def _reminders_loop():
    reminder = DeadlineReminder(telegram_app.bot)
    while True:
        await reminder.check_and_send_reminders()
        await asyncio.sleep(1800)  # каждые 30 минут

def start_reminders():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(_reminders_loop())

# ========= Инициализация =========
def main():
    # Регистрируем хендлеры
    telegram_app.add_handler(CommandHandler("start", start))
    telegram_app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_app_data))

    # Устанавливаем вебхук
    webhook_url = f"https://{config.WEBAPP_URL.split('/')[2]}/{config.BOT_TOKEN}"
    asyncio.get_event_loop().run_until_complete(
        telegram_app.bot.set_webhook(webhook_url)
    )
    logger.info(f"Вебхук установлен: {webhook_url}")

    # Фоновый поток для напоминаний
    reminder_thread = threading.Thread(target=start_reminders, daemon=True)
    reminder_thread.start()

    # Запускаем Flask
    flask_app.run(host='0.0.0.0', port=config.PORT)

if __name__ == "__main__":
    main()