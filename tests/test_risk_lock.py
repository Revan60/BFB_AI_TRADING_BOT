from risk.risk_manager import (
    calculate_drawdown_limit,
    check_risk_lock
)

capital = 1330

limit = calculate_drawdown_limit(
    capital
)

current_capital = 1200

risk_lock = check_risk_lock(
    current_capital,
    limit
)

print(
    f"Risk Limiti: {limit}"
)

print(
    f"Cari Kapital: {current_capital}"
)

print(
    f"Risk Kilidi: {risk_lock}"
)