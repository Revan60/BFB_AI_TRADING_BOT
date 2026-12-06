from risk.daily_limits import (
    get_daily_loss_limit,
    check_daily_loss
)

print(
    "Günlük Limit:",
    get_daily_loss_limit()
)

print(
    "50 AZN Zərər:",
    check_daily_loss(50)
)

print(
    "100 AZN Zərər:",
    check_daily_loss(100)
)

print(
    "150 AZN Zərər:",
    check_daily_loss(150)
)