from risk.take_profit import (
    calculate_take_profit
)

price = 20

target = calculate_take_profit(
    price
)

print(
    "Take Profit:",
    target
)