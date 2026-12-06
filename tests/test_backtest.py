from backtesting.backtest import (
    run_backtest
)

prices = [
    10,
    12,
    11,
    15,
    18,
    8,
    20
]

result = run_backtest(
    prices,
    buy_price=10,
    sell_price=15
)

print(
    "Ümumi əməliyyat:",
    result["total_trades"]
)

print(
    "Qalib əməliyyat:",
    result["winning_trades"]
)

print(
    "Məğlub əməliyyat:",
    result["losing_trades"]
)

print(
    "Win Rate:",
    result["win_rate"],
    "%"
)