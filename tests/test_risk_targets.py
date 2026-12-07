from risk.stop_loss import (
    calculate_stop_loss
)

from risk.take_profit import (
    calculate_take_profit
)

entry_price = 10

stop_loss = calculate_stop_loss(
    entry_price
)

take_profit = calculate_take_profit(
    entry_price
)

print(
    f"Giriş: {entry_price}"
)

print(
    f"Stop Loss: {stop_loss}"
)

print(
    f"Take Profit: {take_profit}"
)

risk = entry_price - stop_loss

reward = take_profit - entry_price

print(
    f"Risk: {risk}"
)

print(
    f"Reward: {reward}"
)

print(
    f"Risk/Reward: 1:{round(reward / risk, 2)}"
)
