# utils/dashboard.py

import json
import os
from rich.console import Console
from rich.table import Table

STATUS_FILE = "logs/strategy_status.json"

def load_strategy_status():
    if not os.path.exists(STATUS_FILE):
        print(f"⚠️ Status file not found at {STATUS_FILE}")
        return {}

    with open(STATUS_FILE, "r") as f:
        full_data = json.load(f)
        return full_data.get("strategies", {})  # ✅ FIXED

def display_dashboard():
    console = Console()
    strategies = load_strategy_status()

    if not strategies:
        console.print("No strategy performance data available.", style="bold red")
        return

    # Sort by sharpe_ratio descending
    sorted_strategies = sorted(
        strategies.items(), key=lambda x: x[1].get("sharpe_ratio", 0), reverse=True
    )

    table = Table(title="📊 Strategy Performance Dashboard", header_style="bold magenta")

    table.add_column("Strategy", style="cyan", no_wrap=True)
    table.add_column("Active", justify="center")
    table.add_column("Sharpe Ratio", justify="right")
    table.add_column("Total Return", justify="right")
    table.add_column("Win Rate", justify="right")

    for strategy, stats in sorted_strategies:
        table.add_row(
            strategy,
            "✅" if stats.get("active") else "❌",
            f"{stats.get('sharpe_ratio', 0):.2f}",
            f"{stats.get('total_return', 0):.2f}",
            f"{stats.get('win_rate', 0):.2f}%",
        )

    console.print(table)

if __name__ == "__main__":
    display_dashboard()
