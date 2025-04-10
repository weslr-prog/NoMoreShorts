# backtester.py

import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import logging
from core.strategy import choose_strategy

logger = logging.getLogger(__name__)
TRADE_LOG_FILE = "backtest/trade_log.csv"

# CONFIGURABLE SETTINGS
STARTING_CASH = 1000
TRADE_COOLDOWN_MINUTES = 5
FEE_PER_TRADE = 0.001  # 0.1% fee
SLIPPAGE = 0.0015       # 0.15% slippage
STOP_LOSS = 0.03        # 3%
TAKE_PROFIT = 0.06      # 6%

def log_trade(timestamp, price, signal, strategy, pnl=None, note=""):
    trade_data = {
        "timestamp": timestamp,
        "price": price,
        "signal": signal,
        "strategy": strategy,
        "pnl": pnl,
        "note": note
    }
    df = pd.DataFrame([trade_data])
    
    if not os.path.exists(TRADE_LOG_FILE):
        df.to_csv(TRADE_LOG_FILE, index=False)
    else:
        df.to_csv(TRADE_LOG_FILE, mode='a', header=False, index=False)

def run_backtest(df):
    df = df.copy()
    if not isinstance(df.index, pd.DatetimeIndex):
        df.index = pd.to_datetime(df.index)

    trades = []
    position = None
    entry_price = 0
    cash = STARTING_CASH
    equity_curve = []
    cooldown_until = df.index[0]

    if os.path.exists(TRADE_LOG_FILE):
        os.remove(TRADE_LOG_FILE)

    for i in range(50, len(df)):
        slice_df = df.iloc[:i].copy()
        current_price = slice_df['close'].iloc[-1]
        current_time = slice_df.index[-1]

        # Slippage-adjusted price
        buy_price = current_price * (1 + SLIPPAGE)
        sell_price = current_price * (1 - SLIPPAGE)

        regime, signal, strategy_name = choose_strategy(slice_df)
        signal = slice_df['signal'].iloc[-1]
        regime = slice_df.get('regime', pd.Series(['unknown'] * len(slice_df))).iloc[-1]

        if current_time < cooldown_until:
            signal = "hold"

        if signal == "buy" and position is None:
            position = "long"
            entry_price = buy_price
            cash -= entry_price * FEE_PER_TRADE
            log_trade(current_time, buy_price, signal, strategy_name)
            cooldown_until = current_time + pd.Timedelta(minutes=TRADE_COOLDOWN_MINUTES)

        elif signal == "sell" and position == "long":
            pnl = sell_price - entry_price - (entry_price + sell_price) * FEE_PER_TRADE
            cash += sell_price - sell_price * FEE_PER_TRADE
            log_trade(current_time, sell_price, signal, strategy_name, pnl)
            trades.append((current_time, "sell", sell_price))
            position = None
            cooldown_until = current_time + pd.Timedelta(minutes=TRADE_COOLDOWN_MINUTES)

        # Stop loss / take profit logic
        if position == "long":
            if sell_price <= entry_price * (1 - STOP_LOSS):
                pnl = sell_price - entry_price - (entry_price + sell_price) * FEE_PER_TRADE
                cash += sell_price - sell_price * FEE_PER_TRADE
                log_trade(current_time, sell_price, "stop_loss", strategy_name, pnl, "Stop Loss")
                trades.append((current_time, "stop_loss", sell_price))
                position = None
                cooldown_until = current_time + pd.Timedelta(minutes=TRADE_COOLDOWN_MINUTES)

            elif sell_price >= entry_price * (1 + TAKE_PROFIT):
                pnl = sell_price - entry_price - (entry_price + sell_price) * FEE_PER_TRADE
                cash += sell_price - sell_price * FEE_PER_TRADE
                log_trade(current_time, sell_price, "take_profit", strategy_name, pnl, "Take Profit")
                trades.append((current_time, "take_profit", sell_price))
                position = None
                cooldown_until = current_time + pd.Timedelta(minutes=TRADE_COOLDOWN_MINUTES)

        # Track equity
        unrealized = (sell_price - entry_price) if position == "long" else 0
        equity = cash + unrealized
        equity_curve.append(equity)

    equity_curve = [STARTING_CASH] * (len(df) - len(equity_curve)) + equity_curve
    df['equity'] = equity_curve
    df['signal'] = slice_df['signal'].values[-1]
    df['regime'] = slice_df.get('regime', pd.Series(['unknown'] * len(df))).values[-1]

    return df, trades

def plot_backtest_results(df, trades, benchmark_symbol='BTC-USD'):
    logger.info("Plotting backtest results")
    plt.style.use("seaborn-v0_8-darkgrid")
    fig, ax = plt.subplots(figsize=(14, 8))

    ax.plot(df.index, df['equity'], label='Strategy Equity', color='blue', linewidth=2)
    benchmark_start = df['close'].iloc[0]
    benchmark = df['close'] / benchmark_start * STARTING_CASH
    ax.plot(df.index, benchmark, label='HODL Benchmark', color='gray', linestyle='--')

    for date, action, price in trades:
        color = 'green' if action in ['buy'] else 'red'
        marker = '^' if action in ['buy'] else 'v'
        ax.plot(date, df.loc[date]['equity'], marker=marker, color=color, markersize=10)

    ax.set_title("LiteBot Backtest Equity Curve with Trade Markers")
    ax.set_ylabel("Equity ($)")
    ax.set_xlabel("Date")
    ax.legend()
    plt.tight_layout()
    plt.show()

    total_return = (df['equity'].iloc[-1] / STARTING_CASH) - 1
    num_trades = len(trades)
    win_trades = [1 for i in range(1, len(trades))
                  if trades[i][1] in ["sell", "take_profit"] and trades[i][2] > trades[i-1][2]]
    win_rate = len(win_trades) / (num_trades / 2) * 100 if num_trades > 1 else 0

    print("\n=== Backtest Summary ===")
    print(f"Final Equity: ${df['equity'].iloc[-1]:.2f}")
    print(f"Total Return: {total_return:.2%}")
    print(f"Number of Trades: {num_trades}")
    print(f"Win Rate: {win_rate:.2f}%")

    # Sharpe Ratio
    returns = pd.Series(df['equity']).pct_change().dropna()
    sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if not returns.empty else 0
    print(f"Sharpe Ratio: {sharpe_ratio:.2f}")

    # Max Drawdown
    cummax = df['equity'].cummax()
    drawdown = (df['equity'] - cummax) / cummax
    max_drawdown = drawdown.min()
    print(f"Max Drawdown: {max_drawdown:.2%}")

    df[['equity', 'regime', 'signal']].to_csv("backtest_equity_report.csv")
    print("\nSaved equity and trade report to backtest_equity_report.csv")
