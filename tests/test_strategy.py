from indicators.rsi import calculate_rsi
from indicators.ema import calculate_ema
from indicators.strategy import get_strategy_signal

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

rsi = calculate_rsi(prices)

ema = calculate_ema(prices)

current_price = prices[-1]

signal = get_strategy_signal(
    rsi,
    current_price,
    ema
)

print(f"RSI: {rsi}")
print(f"EMA: {ema}")
print(f"Cari Qiymət: {current_price}")
print(f"Qərar: {signal}")