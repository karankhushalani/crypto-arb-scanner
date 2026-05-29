import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_TO = os.getenv("EMAIL_TO")


def build_alert_html(opportunities):
    if not opportunities:
        return "<html><body><p>No arbitrage opportunities detected.</p></body></html>"

    rows = "".join(
        f"""
        <tr>
            <td><b>{o['coin']}</b></td>
            <td>{o['buy_exchange'].capitalize()}</td>
            <td>{o['sell_exchange'].capitalize()}</td>
            <td>${o['buy_price']:,.2f}</td>
            <td>${o['sell_price']:,.2f}</td>
            <td style="color:#2e7d32;font-weight:bold">{o['spread_pct']:.2f}%</td>
        </tr>"""
        for o in opportunities
    )

    return f"""
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0d1117; padding: 20px; }}
            .container {{ max-width: 700px; margin: auto; background: #161b22; border-radius: 8px; padding: 24px; border: 1px solid #30363d; }}
            h2 {{ color: #58a6ff; margin-top: 0; }}
            .summary {{ color: #8b949e; font-size: 14px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th {{ background: #21262d; color: #c9d1d9; padding: 10px; text-align: left; font-size: 12px; text-transform: uppercase; border-bottom: 1px solid #30363d; }}
            td {{ padding: 10px; border-bottom: 1px solid #21262d; font-size: 14px; color: #c9d1d9; }}
            tr:hover td {{ background: #1c2128; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Arbitrage Alert</h2>
            <p class="summary">{len(opportunities)} opportunity(ies) with ≥1% spread detected</p>
            <table>
                <tr><th>Coin</th><th>Buy</th><th>Sell</th><th>Buy Price</th><th>Sell Price</th><th>Spread</th></tr>
                {rows}
            </table>
            <p style="font-size:11px;color:#484f58;margin-top:20px;">Crypto Arbitrage Scanner</p>
        </div>
    </body>
    </html>"""


def send_alert(opportunities):
    if not all([SMTP_USER, SMTP_PASS, EMAIL_FROM, EMAIL_TO]):
        logger.warning("SMTP not configured — skipping alert email.")
        return False

    html = build_alert_html(opportunities)
    subject = f"Arbitrage Alert — {len(opportunities)} opportunity(ies) detected"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg.attach(MIMEText(html, "html"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        logger.info("Alert email sent to %s", EMAIL_TO)
        return True
    except Exception as e:
        logger.error("Failed to send alert email: %s", e)
        return False
