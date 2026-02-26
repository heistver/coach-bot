import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

import config
from ai.analyst import generate_morning_summary

logger = logging.getLogger(__name__)


async def morning_job(bot) -> None:
    logger.info("Running morning_job for chat_id=%s", config.MY_CHAT_ID)
    try:
        summary = await generate_morning_summary(config.MY_CHAT_ID)
        await bot.send_message(chat_id=config.MY_CHAT_ID, text=summary)
        logger.info("Morning summary sent successfully")
    except Exception:
        logger.exception("morning_job failed")


def create_scheduler(bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)
    scheduler.add_job(
        morning_job,
        trigger=CronTrigger(hour=config.MORNING_HOUR, minute=0, timezone=config.TIMEZONE),
        args=[bot],
        id="morning_summary",
        replace_existing=True,   # не дублирует задачу при перезапуске
    )
    return scheduler
