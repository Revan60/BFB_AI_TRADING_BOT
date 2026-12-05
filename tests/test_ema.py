from indicators.ema import (
    calculate_ema
)

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

ema = calculate_ema(
    prices
)

print(
    f"EMA: {ema}"
)