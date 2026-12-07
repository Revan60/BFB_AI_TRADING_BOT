from risk.stop_loss import (
    calculate_stop_loss
)

entry_price = 10

stop_loss = calculate_stop_loss(
    entry_price
)

print(
    f"Giriş Qiyməti: {entry_price}"
)

print(
    f"Stop Loss: {stop_loss}"
)