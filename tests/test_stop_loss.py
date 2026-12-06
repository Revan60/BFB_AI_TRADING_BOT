from risk.stop_loss import (
    calculate_stop_loss
)

price = 20

stop_loss = calculate_stop_loss(
    price
)

print(
    "Stop Loss:",
    stop_loss
)
