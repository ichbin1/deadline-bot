from datetime import datetime
import pytz

MOSCOW_TZ = pytz.timezone('Europe/Moscow')
UTC_TZ = pytz.UTC

def now_moscow():
    return datetime.now(MOSCOW_TZ)

def utc_to_moscow(utc_dt):
    if utc_dt.tzinfo is None:
        utc_dt = UTC_TZ.localize(utc_dt)
    return utc_dt.astimezone(MOSCOW_TZ)

def moscow_to_utc_naive(moscow_dt):
    if moscow_dt.tzinfo is None:
        moscow_dt = MOSCOW_TZ.localize(moscow_dt)
    utc_dt = moscow_dt.astimezone(UTC_TZ)
    return utc_dt.replace(tzinfo=None)

def parse_datetime_str(date_str, time_str="23:59"):
    """Парсит строку даты в московское время, возвращает naive UTC"""
    for fmt in ["%Y-%m-%d", "%d.%m.%Y", "%d.%m.%y"]:
        try:
            date_obj = datetime.strptime(date_str, fmt)
            break
        except ValueError:
            continue
    else:
        raise ValueError("Неверный формат даты")
    time_obj = datetime.strptime(time_str, "%H:%M")
    naive_moscow = datetime.combine(date_obj.date(), time_obj.time())
    return moscow_to_utc_naive(MOSCOW_TZ.localize(naive_moscow))