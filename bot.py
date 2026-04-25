import logging
from telegram import Update, KeyboardButton, WebAppInfo, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import config
import database as db
from reminders import DeadlineReminder
from time_utils import parse_datetime_str

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.add_deadline  # просто убедимся, что таблица создана, можно проигнорировать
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
    """Обрабатывает данные из Mini App"""
    raw = update.effective_message.web_app_data.data
    try:
        data = json.loads(raw)
        user_id = update.effective_user.id
        if data.get("action") == "add":
            title = data["title"]
            desc = data.get("desc", "")
            datetime_str = data["datetime"]
            # datetime_str в формате "2025-04-25T23:59"
            date_part, time_part = datetime_str.split('T')
            due_utc = parse_datetime_str(date_part, time_part)
            dl_id = db.add_deadline(user_id, title, desc, due_utc)
            if dl_id:
                await update.message.reply_text("✅ Дедлайн добавлен!")
            else:
                await update.message.reply_text("❌ Ошибка при добавлении.")
    except Exception as e:
        logger.error(f"Ошибка обработки WebApp данных: {e}")
        await update.message.reply_text("❌ Некорректные данные.")

def main():
    app = Application.builder().token(config.BOT_TOKEN).build()

    # Планировщик напоминаний
    reminder = DeadlineReminder(app.bot)
    job_queue = app.job_queue
    job_queue.run_repeating(reminder.check_and_send_reminders, interval=1800, first=10)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_app_data))

    logger.info("Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()