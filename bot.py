import os
import signal
import sys
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from telegram import Bot
from telegram.error import TelegramError


def render_template(template: str) -> str:
    now = datetime.now()
    return template.format(
        now=now,
        iso=now.isoformat(timespec="seconds"),
        date=now.strftime("%Y-%m-%d"),
        time=now.strftime("%H:%M:%S"),
        timestamp=int(now.timestamp()),
    )


def send_message(bot: Bot, chat_id: str, template: str) -> None:
    text = render_template(template)
    try:
        bot.send_message(chat_id=chat_id, text=text)
        print(f"Sent to {chat_id}: {text}")
    except TelegramError as exc:
        print(f"Send failed: {exc}")


def main() -> int:
    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    interval_seconds = int(os.getenv("INTERVAL_SECONDS", "1800"))
    template = os.getenv(
        "MESSAGE_TEMPLATE",
        "提醒: 现在是 {time} (日期 {date})",
    )

    if not token or not chat_id:
        print("Missing BOT_TOKEN or CHAT_ID in environment.")
        return 1

    bot = Bot(token=token)
    scheduler = BackgroundScheduler(timezone=os.getenv("TIMEZONE", "Asia/Shanghai"))
    scheduler.add_job(
        send_message,
        trigger=IntervalTrigger(seconds=interval_seconds),
        args=[bot, chat_id, template],
        id="interval_notify",
        replace_existing=True,
    )
    scheduler.start()

    def shutdown(_signo, _frame):
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print(
        "Bot started. Interval seconds: "
        f"{interval_seconds}. Chat ID: {chat_id}."
    )
    print(
        "Template variables: {now}, {iso}, {date}, {time}, {timestamp}"
    )

    try:
        signal.pause()
    except AttributeError:
        while True:
            signal.sigwait({signal.SIGINT, signal.SIGTERM})

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
