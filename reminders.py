import logging
from datetime import timedelta
from time_utils import now_moscow, utc_to_moscow
import database as db

logger = logging.getLogger(__name__)

class DeadlineReminder:
    def __init__(self, bot):
        self.bot = bot

    async def check_and_send_reminders(self):
        try:
            session = db.Session()
            deadlines = session.query(db.Deadline).filter(
                db.Deadline.completed == False
            ).all()
            now = now_moscow()
            for dl in deadlines:
                dl_moscow = utc_to_moscow(dl.due_date)
                time_left = dl_moscow - now
                if timedelta(hours=23) <= time_left <= timedelta(days=1, hours=1):
                    await self.send_reminder(dl.user_id, dl, "день")
                elif timedelta(minutes=59) <= time_left <= timedelta(hours=1):
                    await self.send_reminder(dl.user_id, dl, "час")
            session.close()
        except Exception as e:
            logger.error(f"Ошибка в напоминаниях: {e}")

    async def send_reminder(self, user_id, deadline, period):
        text = f"🔔 Напоминание за {period}!\n" \
               f"📚 {deadline.title}\n" \
               f"📋 {deadline.description}\n" \
               f"⏰ {utc_to_moscow(deadline.due_date).strftime('%d.%m.%Y %H:%M')}"
        try:
            await self.bot.send_message(chat_id=user_id, text=text)
        except Exception as e:
            logger.error(f"Не удалось отправить напоминание: {e}")