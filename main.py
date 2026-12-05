from config import *
from reports.performance import (
    calculate_profit,
    calculate_profit_percent
)
from trading.portfolio import (
    calculate_position_value,
    get_portfolio_summary
)
from database.account import get_account_info

from trading.portfolio import (
    calculate_position_value
)

from risk.risk_manager import (
    calculate_drawdown_limit,
    get_risk_status
)

balance, trading_mode = get_account_info()

portfolio_value = calculate_position_value()

positions = get_portfolio_summary()

total_capital = balance + portfolio_value

risk_limit = calculate_drawdown_limit(
    total_capital
)

risk_status = get_risk_status(
    total_capital,
    risk_limit
)
profit = calculate_profit(
    total_capital,
    INITIAL_CAPITAL
)

profit_percent = calculate_profit_percent(
    total_capital,
    INITIAL_CAPITAL
)
print("=" * 50)
print(PROJECT_NAME)
print("=" * 50)

print(f"Versiya: {VERSION}")
print(f"Rejim: {trading_mode}")

print(f"Balans: {balance} AZN")
print(f"Portfel Dəyəri: {portfolio_value} AZN")
print("\nPORTFEL")

for position in positions:

    symbol = position[0]
    quantity = position[1]
    price = position[2]

    print(
        f"{symbol} | {quantity} lot | {price} AZN"
    )
print(f"Ümumi Kapital: {total_capital} AZN")

print(f"Risk Limiti: {risk_limit} AZN")
print(f"Risk Status: {risk_status}")
print(f"Mənfəət: {profit:.2f} AZN")
print(f"Gəlirlilik: {profit_percent:.2f}%")
print("\nBFB AI Trading Bot başladı.")
