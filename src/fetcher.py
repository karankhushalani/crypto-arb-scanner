import requests
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)

COINS = ["BTC", "ETH", "SOL"]
EXCHANGES = ["binance", "kraken", "kucoin"]

TIMEOUT = 10
SESSION = requests.Session()

BINANCE_URL = "https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
KRAKEN_URL = "https://api.kraken.com/0/public/Ticker?pair={symbol}"
KUCOIN_URL = "https://api.kucoin.com/api/v1/market/orderbook/level1?symbol={symbol}"

SYMBOL_MAP = {
    ("binance", "BTC"): "BTCUSDT",
    ("binance", "ETH"): "ETHUSDT",
    ("binance", "SOL"): "SOLUSDT",
    ("kraken", "BTC"): "XBTUSDT",
    ("kraken", "ETH"): "ETHUSDT",
    ("kraken", "SOL"): "SOLUSDT",
    ("kucoin", "BTC"): "BTC-USDT",
    ("kucoin", "ETH"): "ETH-USDT",
    ("kucoin", "SOL"): "SOL-USDT",
}


def _fetch_price(exchange, coin):
    symbol = SYMBOL_MAP.get((exchange, coin))
    if not symbol:
        return exchange, coin, None

    try:
        if exchange == "binance":
            url = BINANCE_URL.format(symbol=symbol)
            resp = SESSION.get(url, timeout=TIMEOUT)
            resp.raise_for_status()
            price = float(resp.json()["price"])

        elif exchange == "kraken":
            url = KRAKEN_URL.format(symbol=symbol)
            resp = SESSION.get(url, timeout=TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            if data.get("error"):
                logger.warning("Kraken error for %s: %s", symbol, data["error"])
                return exchange, coin, None
            pair_data = data["result"].get(symbol)
            if not pair_data:
                return exchange, coin, None
            price = float(pair_data["c"][0])

        elif exchange == "kucoin":
            url = KUCOIN_URL.format(symbol=symbol)
            resp = SESSION.get(url, timeout=TIMEOUT)
            resp.raise_for_status()
            price = float(resp.json()["data"]["price"])

        else:
            return exchange, coin, None

        return exchange, coin, price

    except requests.exceptions.Timeout:
        logger.warning("Timeout fetching %s %s", exchange, coin)
        return exchange, coin, None
    except Exception as e:
        logger.warning("Error fetching %s %s: %s", exchange, coin, e)
        return exchange, coin, None


def fetch_all_prices():
    prices = {coin: {} for coin in COINS}
    tasks = [(ex, coin) for ex in EXCHANGES for coin in COINS]

    with ThreadPoolExecutor(max_workers=9) as pool:
        fut_map = {pool.submit(_fetch_price, ex, coin): (ex, coin) for ex, coin in tasks}
        for fut in as_completed(fut_map):
            ex, coin, price = fut.result()
            if price is not None:
                prices[coin][ex] = price

    return prices
