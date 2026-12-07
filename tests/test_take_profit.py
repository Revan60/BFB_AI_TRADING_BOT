from risk.take_profit import (
    calculate_take_profit
)

entry_price = 10

take_profit = calculate_take_profit(
    entry_price
)

print(
    f"Giriş Qiyməti: {entry_price}"
)

print(
    f"Take Profit: {take_profit}"
)