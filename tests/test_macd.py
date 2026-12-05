from indicators.macd import (
    calculate_macd
)

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

macd = calculate_macd(
    prices
)

print(
    f"MACD: {macd}"
)