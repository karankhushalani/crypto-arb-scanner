# Crypto Arbitrage Scanner

Real-time scanner that monitors BTC, ETH, and SOL price differences across Binance, Kraken, and KuCoin. Detects arbitrage opportunities with ≥1% spread and alerts you via email.

## How It Works

1. **Fetch** — Every 30 seconds, pulls the latest price for each coin from all three exchange REST APIs concurrently.
2. **Scan** — Calculates the percentage spread between every exchange pair for each coin.
3. **Alert** — When spread ≥1%, logs to SQLite and sends an HTML email alert.
4. **Display** — Live terminal dashboard shows current prices and recent opportunities.

### Screening Criterion

| Condition | Threshold |
|-----------|-----------|
| Inter-exchange spread | ≥ 1.0% |

Spread = `(higher_price - lower_price) / lower_price × 100`

## Project Structure

```
crypto-arb-scanner/
├── src/
│   ├── fetcher.py     # Exchange REST API clients (Binance, Kraken, KuCoin)
│   ├── scanner.py     # Spread calculation & opportunity detection
│   ├── database.py    # SQLite storage layer
│   ├── emailer.py     # SMTP email alert builder & sender
│   ├── display.py     # Rich terminal live dashboard
│   └── scheduler.py   # APScheduler (every 30s)
├── main.py            # Entry point — live display + scheduler
├── .env.example       # SMTP environment variables
├── requirements.txt   # Python dependencies
└── README.md
```

## Setup

### 1. Enter directory

```bash
cd crypto-arb-scanner
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment (optional)

```bash
cp .env.example .env
```

Edit `.env` with SMTP credentials to receive email alerts. For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833). The scanner works without SMTP — it just logs to the database and terminal.

### 5. Run

```bash
python main.py
```

A live dashboard updates in your terminal every second. Prices are refreshed every 30 seconds.

## Exchanges & APIs Used

| Exchange | API Endpoint | Rate Limit |
|----------|-------------|------------|
| Binance  | `GET /api/v3/ticker/price` | 1200 req/min |
| Kraken   | `GET /0/public/Ticker` | 1 req/3s (burst: 15/3s) |
| KuCoin   | `GET /api/v1/market/orderbook/level1` | 30 req/3s |

All three are public endpoints requiring no authentication for price data.

## Database

Results are stored in `arbitrage.db` (SQLite). Query with any SQLite client:

```sql
SELECT * FROM arbitrage_opportunities ORDER BY detected_at DESC LIMIT 20;
```

## Screenshots

![Live Dashboard](screenshots/crypto-arb-scanner.png)

## Adding Coins or Exchanges

Edit `COINS` and `EXCHANGES` in `src/fetcher.py`, then add the symbol mapping and a fetch handler.
