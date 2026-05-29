import itertools
import logging

logger = logging.getLogger(__name__)

MIN_SPREAD_PCT = 1.0


def calc_spread(prices):
    opportunities = []
    for coin, exchange_prices in prices.items():
        available = list(exchange_prices.items())
        for (ex_a, price_a), (ex_b, price_b) in itertools.combinations(available, 2):
            if price_a <= 0 or price_b <= 0:
                continue
            lower = min(price_a, price_b)
            higher = max(price_a, price_b)
            spread = (higher - lower) / lower * 100

            if spread >= MIN_SPREAD_PCT:
                opp = {
                    "coin": coin,
                    "buy_exchange": ex_a if price_a == lower else ex_b,
                    "sell_exchange": ex_b if price_a == lower else ex_a,
                    "buy_price": lower,
                    "sell_price": higher,
                    "spread_pct": round(spread, 2),
                }
                opportunities.append(opp)

    return opportunities
