from risk.risk_manager import (
    calculate_drawdown_limit,
    get_risk_status
)

capital = 1330

limit = calculate_drawdown_limit(
    capital
)

status = get_risk_status(
    1200,
    limit
)

print(
    f"Risk Status: {status}"
)