from backtesting.strategy_backtest import (
    run_strategy_backtest
)

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

result = run_strategy_backtest(
    prices
)

print(
    "BUY siqnalları:",
    result["buy_signals"]
)

print(
    "SELL siqnalları:",
    result["sell_signals"]
)