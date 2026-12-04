from database.account import get_account_info

from trading.portfolio import (
    calculate_position_value
)

balance, mode = get_account_info()

portfolio_value = calculate_position_value()

total_capital = (
    balance +
    portfolio_value
)

print(
    f"Balans: {balance} AZN"
)

print(
    f"Portfel: {portfolio_value} AZN"
)

print(
    f"Ümumi Kapital: {total_capital} AZN"
)