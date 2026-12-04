from risk.risk_manager import (
    calculate_drawdown_limit
)

capital = 1330

limit = calculate_drawdown_limit(
    capital
)

print(
    f"Kapital: {capital}"
)

print(
    f"5% Risk Limiti: {limit}"
)
