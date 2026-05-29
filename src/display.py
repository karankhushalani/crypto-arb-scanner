from datetime import datetime
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.console import Group
from rich.text import Text
from rich import box
import logging

logger = logging.getLogger(__name__)


def build_table(prices, last_opp, all_opps):
    layout = Layout()

    price_table = Table(title="Current Prices (USDT)", box=box.ROUNDED, header_style="bold cyan")
    price_table.add_column("Coin", style="bold yellow")
    price_table.add_column("Binance", justify="right")
    price_table.add_column("Kraken", justify="right")
    price_table.add_column("KuCoin", justify="right")

    coins = ["BTC", "ETH", "SOL"]
    for coin in coins:
        ex_prices = prices.get(coin, {})
        row = [coin]
        for ex in ["binance", "kraken", "kucoin"]:
            p = ex_prices.get(ex)
            if p is not None:
                row.append(f"${p:,.2f}" if p >= 1 else f"${p:.4f}")
            else:
                row.append("[dim]—[/dim]")
        price_table.add_row(*row)

    layout.split_column(
        Layout(price_table, name="prices"),
        Layout(name="bottom"),
    )

    if last_opp:
        opp_panel = Panel(
            f"[bold green]{last_opp['coin']}[/bold green]: "
            f"Buy [bold]{last_opp['buy_exchange'].capitalize()}[/bold] @ "
            f"[green]${last_opp['buy_price']:,.2f}[/green] → "
            f"Sell [bold]{last_opp['sell_exchange'].capitalize()}[/bold] @ "
            f"[green]${last_opp['sell_price']:,.2f}[/green] "
            f"[[bold yellow]{last_opp['spread_pct']:.2f}% spread[/bold yellow]]",
            title="[bold]Last Opportunity[/bold]",
            border_style="green",
        )
    else:
        opp_panel = Panel(
            "[dim]No opportunities detected yet.[/dim]",
            title="[bold]Last Opportunity[/bold]",
            border_style="dim",
        )

    recent_table = Table(box=box.SIMPLE, header_style="bold dim")
    recent_table.add_column("Time", style="dim")
    recent_table.add_column("Coin")
    recent_table.add_column("Action", style="green")
    recent_table.add_column("Spread", justify="right")

    for o in all_opps[-5:]:
        t = o.get("detected_at", "")
        if isinstance(t, datetime):
            t = t.strftime("%H:%M:%S")
        recent_table.add_row(
            str(t),
            o["coin"],
            f"{o['buy_exchange'].capitalize()} → {o['sell_exchange'].capitalize()}",
            f"{o['spread_pct']:.2f}%",
        )

    if not all_opps:
        recent_table.add_row("[dim]—[/dim]", "[dim]—[/dim]", "[dim]—[/dim]", "[dim]—[/dim]")

    bottom_group = Group(
        opp_panel,
        Panel(recent_table, title="[bold]Recent Opportunities[/bold]", border_style="blue"),
    )
    layout["bottom"].update(bottom_group)

    return Panel(layout, title="[bold]Crypto Arbitrage Scanner[/bold]", border_style="bright_blue")


def format_display(state):
    return build_table(state["prices"], state["last_opportunity"], state["opportunities"])
