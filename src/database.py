import sqlite3
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

DB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(DB_DIR, "arbitrage.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS arbitrage_opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coin TEXT NOT NULL,
            buy_exchange TEXT NOT NULL,
            sell_exchange TEXT NOT NULL,
            buy_price REAL,
            sell_price REAL,
            spread_pct REAL,
            detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_detected_at ON arbitrage_opportunities(detected_at)
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialised at %s", DB_PATH)


def save_opportunity(opp):
    conn = get_connection()
    now = datetime.now()
    conn.execute(
        """
        INSERT INTO arbitrage_opportunities
            (coin, buy_exchange, sell_exchange, buy_price, sell_price, spread_pct, detected_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (opp["coin"], opp["buy_exchange"], opp["sell_exchange"],
         opp["buy_price"], opp["sell_price"], opp["spread_pct"], now),
    )
    conn.commit()
    conn.close()


def get_recent(limit=20):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT coin, buy_exchange, sell_exchange, buy_price, sell_price, spread_pct, detected_at
        FROM arbitrage_opportunities
        ORDER BY detected_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
