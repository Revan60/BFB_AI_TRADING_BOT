from trading.portfolio import (
    get_portfolio_summary
)

positions = get_portfolio_summary()

print("\nPORTFEL")

for position in positions:

    symbol = position[0]
    quantity = position[1]
    price = position[2]

    print(
        f"{symbol} | {quantity} lot | {price} AZN"
    )