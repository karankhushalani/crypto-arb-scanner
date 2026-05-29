import logging
import signal
import sys
import time
import threading
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from rich.console import Console

from src.fetcher import fetch_all_prices
from src.scanner import calc_spread
from src.database import init_db, save_opportunity, get_recent
from src.emailer import send_alert
from src.display import format_display
from src.scheduler import setup_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logging.getLogger("apscheduler").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

console = Console()

state = {
    "prices": {},
    "last_opportunity": None,
    "opportunities": [],
    "last_run": None,
}
state_lock = threading.Lock()

shutdown_event = False
refresh_event = threading.Event()


def handle_shutdown(*args):
    global shutdown_event
    shutdown_event = True


signal.signal(signal.SIGINT, handle_shutdown)
signal.signal(signal.SIGTERM, handle_shutdown)


def run_scan():
    global state
    logger.info("Scanning prices...")

    prices = fetch_all_prices()
    opportunities = calc_spread(prices)

    with state_lock:
        state["prices"] = prices
        state["last_run"] = datetime.now()
        state["last_opportunity"] = opportunities[-1] if opportunities else state.get("last_opportunity")

        for opp in opportunities:
            already_seen = any(
                o["coin"] == opp["coin"]
                and o["buy_exchange"] == opp["buy_exchange"]
                and abs(o["spread_pct"] - opp["spread_pct"]) < 0.01
                for o in state["opportunities"][-10:]
            )
            if already_seen:
                continue
            state["opportunities"].append(opp)

            opp["detected_at"] = datetime.now()
            save_opportunity(opp)
            logger.info(
                "OPPORTUNITY: %s — Buy on %s @ $%.2f → Sell on %s @ $%.2f (spread: %.2f%%)",
                opp["coin"], opp["buy_exchange"].capitalize(),
                opp["buy_price"], opp["sell_exchange"].capitalize(),
                opp["sell_price"], opp["spread_pct"],
            )

    if opportunities:
        send_alert(opportunities)

    logger.info("Scan complete — %d opportunities found.", len(opportunities))
    refresh_event.set()


def main():
    logger.info("Starting Crypto Arbitrage Scanner...")
    init_db()

    with state_lock:
        saved = get_recent(limit=5)
        saved.reverse()
        state["opportunities"] = saved
        if saved:
            state["last_opportunity"] = saved[-1]

    logger.info("Running initial scan...")
    run_scan()

    scheduler = setup_scheduler(run_scan, interval_seconds=30)

    logger.info("Display active. Press Ctrl+C to stop.")

    with state_lock:
        console.print(format_display(state))

    while not shutdown_event:
        if refresh_event.wait(timeout=1):
            refresh_event.clear()
            console.clear()
            with state_lock:
                console.print(format_display(state))

    scheduler.shutdown(wait=False)
    logger.info("Shut down. Goodbye.")


if __name__ == "__main__":
    main()
