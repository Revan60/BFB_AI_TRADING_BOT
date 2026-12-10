from market.market_data import (
    get_live_price,
    get_price_history
)

print(
    get_live_price("AAPL")
)

print(
    len(
        get_price_history("AAPL")
    )
)