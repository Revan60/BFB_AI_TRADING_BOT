from indicators.rsi import calculate_rsi
from indicators.rsi_signal import get_rsi_signal

prices = [
    10, 11, 12, 11, 13,
    14, 15, 14, 16, 18
]

rsi = calculate_rsi(prices)

signal = get_rsi_signal(rsi)

print(f"RSI: {rsi}")
print(f"Siqnal: {signal}")