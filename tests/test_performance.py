from reports.performance import (
    calculate_profit,
    calculate_profit_percent
)

initial_capital = 1000

current_capital = 1330

profit = calculate_profit(
    current_capital,
    initial_capital
)

profit_percent = calculate_profit_percent(
    current_capital,
    initial_capital
)

print(
    f"Mənfəət: {profit} AZN"
)

print(
    f"Gəlirlilik: {profit_percent:.2f}%"
)