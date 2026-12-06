from trading.position_sizing import (
    calculate_position_size
)

capital = 1000
risk_percent = 2

entry_price = 12
stop_loss_price = 11

size = calculate_position_size(
    capital,
    risk_percent,
    entry_price,
    stop_loss_price
)

print("Lot sayı:", size)