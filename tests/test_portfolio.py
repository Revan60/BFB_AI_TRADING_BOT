from trading.portfolio import (
    create_position,
    show_portfolio
)

create_position(
    "ABB",
    5,
    10
)

portfolio = show_portfolio()

print("\nPORTFEL")

for position in portfolio:
    print(position)
