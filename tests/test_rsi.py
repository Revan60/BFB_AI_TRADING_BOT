from indicators.rsi import (
    calculate_rsi
)

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

rsi = calculate_rsi(
    prices
)

print(
    f"RSI: {rsi}"
)