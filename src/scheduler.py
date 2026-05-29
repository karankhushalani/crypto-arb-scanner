import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)


def setup_scheduler(job_func, interval_seconds=30):
    scheduler = BackgroundScheduler(daemon=False)
    scheduler.add_job(
        func=job_func,
        trigger=IntervalTrigger(seconds=interval_seconds),
        id="arb_scan",
        name=f"Scan every {interval_seconds}s",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — scanning every %ds.", interval_seconds)
    return scheduler
