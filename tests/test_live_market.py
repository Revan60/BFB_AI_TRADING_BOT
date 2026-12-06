from market.market_data import (
    get_live_price
)

symbols = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "TSLA"
]

for symbol in symbols:

    price = get_live_price(
        symbol
    )

    print(
        symbol,
        ":",
        price
    )