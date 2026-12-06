from market.market_data import (
    get_live_price
)

price = get_live_price(
    "AAPL"
)

print(
    "AAPL:",
    price
)