# utils/analyze_trades.py

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np
import logging

logger = logging.getLogger(__name__)

sns.set(style="whitegrid")

def analyze_trade_log(file_path=None, initial_equity=10000, risk_free_rate=0.01):
    if file_path is None:
        log_dir = os.path.join("logs", "trades")
        log_files = sorted(os.listdir(log_dir))
        if not log_files:
            print("No trade log files found.")
            return
        file_path = os.path.join(log_dir, log_files[-1])

    df = pd.read_csv(file_path)
    if df.empty:
        print("Trade log is empty.")
        return

    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['pnl'] = df.get('pnl', 0).fillna(0)
    df['symbol'] = df.get('symbol', 'UNKNOWN')
    df.sort_values("timestamp", inplace=True)

    print(f"\n📊 Analyzing file: {file_path}")
    print(f"Total trades: {len(df)}")

    # === PLOTS ===
    plt.figure(figsize=(8, 4))
    sns.countplot(data=df, x='signal', palette='pastel')
    plt.title("Trades by Signal")
    plt.tight_layout()
    plt.show()

    if 'regime' in df.columns:
        plt.figure(figsize=(8, 4))
        sns.countplot(data=df, x='regime', palette='muted')
        plt.title("Trades by Market Regime")
        plt.tight_layout()
        plt.show()

        # === Per-Strategy Metrics ===
    if 'strategy' in df.columns:
        print("\n=== Per-Strategy Summary ===")
        strategy_groups = df.groupby('strategy')

        for strategy, group in strategy_groups:
            wins = group[group['pnl'] > 0].shape[0]
            losses = group[group['pnl'] <= 0].shape[0]
            total = wins + losses
            win_rate = (wins / total) * 100 if total else 0
            avg_pnl = group['pnl'].mean()

            print(f"📈 {strategy}")
            print(f"  Trades: {total}")
            print(f"  Win Rate: {win_rate:.2f}%")
            print(f"  Avg PnL: {avg_pnl:.2f}")


    df.set_index('timestamp').resample('1H').size().plot(figsize=(10, 4), title="Trades Over Time", lw=2)
    plt.ylabel("Trade Count")
    plt.tight_layout()
    plt.show()

    # === EQUITY CURVE ===
    equity = initial_equity
    equity_curve = []
    timestamps = []
    open_positions = {}
    win_trades = 0
    loss_trades = 0

    for _, row in df.iterrows():
        symbol = row['symbol']
        timestamp = row['timestamp']
        signal = row['signal']
        price = row['price']
        pnl = row['pnl']

        if signal == 'buy':
            open_positions[symbol] = price
        elif signal == 'sell':
            entry_price = open_positions.pop(symbol, None)
            if entry_price is not None:
                trade_pnl = price - entry_price
                equity += trade_pnl
                if trade_pnl > 0:
                    win_trades += 1
                else:
                    loss_trades += 1
        timestamps.append(timestamp)
        equity_curve.append(equity)

    eq_df = pd.DataFrame({"timestamp": timestamps, "equity": equity_curve}).drop_duplicates()
    eq_df.set_index("timestamp", inplace=True)

    plt.figure(figsize=(12, 5))
    plt.plot(eq_df.index, eq_df['equity'], color='blue', lw=2, label='Equity Curve')
    plt.title("Strategy Equity Curve")
    plt.ylabel("Equity ($)")
    plt.xlabel("Date")
    plt.legend()
    plt.tight_layout()
    plt.show()

    # === METRICS ===
    final_equity = equity_curve[-1]
    total_return = (final_equity - initial_equity) / initial_equity
    total_trades = win_trades + loss_trades
    win_rate = win_trades / total_trades * 100 if total_trades else 0

    # Max Drawdown
    equity_series = pd.Series(equity_curve, index=timestamps)
    roll_max = equity_series.cummax()
    drawdown = equity_series / roll_max - 1
    max_drawdown = drawdown.min()

    # Sharpe Ratio
    returns = equity_series.pct_change().dropna()
    sharpe_ratio = (returns.mean() - risk_free_rate / 252) / returns.std() * np.sqrt(252) if not returns.empty else 0

    # CAGR
    days = (eq_df.index[-1] - eq_df.index[0]).days
    years = days / 365.25
    cagr = (final_equity / initial_equity) ** (1 / years) - 1 if years > 0 else 0

    # Sortino Ratio
    downside_returns = returns[returns < 0]
    downside_std = downside_returns.std()
    sortino_ratio = (returns.mean() - risk_free_rate / 252) / downside_std * np.sqrt(252) if downside_std > 0 else 0

    # Monthly Returns
    monthly_returns = eq_df['equity'].resample('M').last().pct_change().dropna()

        # === Monthly Returns Heatmap ===
    monthly_eq = eq_df['equity'].resample('M').last()
    monthly_returns = monthly_eq.pct_change().dropna()
    monthly_returns_df = monthly_returns.to_frame(name="return")
    monthly_returns_df['year'] = monthly_returns_df.index.year
    monthly_returns_df['month'] = monthly_returns_df.index.strftime('%b')

    heatmap_data = monthly_returns_df.pivot_table(index='year', columns='month', values='return')
    month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul',
                   'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    heatmap_data = heatmap_data.reindex(columns=month_order)

    plt.figure(figsize=(12, 6))
    sns.heatmap(heatmap_data * 100, annot=True, fmt=".1f", cmap="RdYlGn", center=0,
                cbar_kws={"label": "Monthly Return (%)"})
    plt.title("📅 Monthly Return Heatmap")
    plt.ylabel("Year")
    plt.xlabel("Month")
    plt.tight_layout()
    plt.savefig("backtest/monthly_returns_heatmap.png")
    plt.show()



        # === OUTPUT ===
    strategy_summary = ""
    if 'strategy' in df.columns:
        strategy_summary += "\n=== Per-Strategy Metrics ===\n"
        strategy_summary += f"{'Strategy':<20}{'Trades':<10}{'Win Rate':<12}{'Avg PnL'}\n"
        strategy_summary += "-" * 50 + "\n"
        for strategy, group in strategy_groups:
            wins = group[group['pnl'] > 0].shape[0]
            losses = group[group['pnl'] <= 0].shape[0]
            total = wins + losses
            win_rate = (wins / total) * 100 if total else 0
            avg_pnl = group['pnl'].mean()
            strategy_summary += f"{strategy:<20}{total:<10}{win_rate:<12.2f}{avg_pnl:.2f}\n"

    summary = f"""
=== 📈 Backtest Summary ===

Final Equity: {final_equity:,.2f} USD
Total Return: {total_return:.2%}
CAGR: {cagr:.2%}
Number of Closed Trades: {total_trades}
Win Rate: {win_rate:.2f}%
Max Drawdown: {max_drawdown:.2%}
Sharpe Ratio: {sharpe_ratio:.2f}
Sortino Ratio: {sortino_ratio:.2f}

Monthly Returns:
{monthly_returns.to_string(float_format="%.2%%")}

{strategy_summary}
"""

    print(summary)

    # === Save to Report File ===
    report_path = os.path.join("backtest", "summary_report.txt")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)

    with open(report_path, "w") as f:
        f.write(summary)

    print(f"\n✅ Summary saved to: {report_path}")



