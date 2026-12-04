from risk.risk_manager import (
    calculate_drawdown_limit,
    check_risk_lock
)

capital = 1000

limit = calculate_drawdown_limit(
    capital
)

current_capital = 900

risk_lock = check_risk_lock(
    current_capital,
    limit
)

print(
    "Risk Kilidi:",
    risk_lock
)