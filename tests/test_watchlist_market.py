from market.market_data import (
    get_live_price
)

from market.watchlist import (
    WATCHLIST
)

for symbol in WATCHLIST:

    price = get_live_price(
        symbol
    )

    print(
        symbol,
        price
    )