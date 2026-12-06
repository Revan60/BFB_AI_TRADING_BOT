from backtesting.timemachine import (
    simulate_trades
)

result = simulate_trades(
    win_rate=60,
    simulations=100
)

print(
    "Qalib:",
    result["wins"]
)

print(
    "Məğlub:",
    result["losses"]
)