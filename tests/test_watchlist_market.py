from market.market_data import (
    get_live_price
)

from market.watchlist import (
    ALL_WATCHLIST
)

for symbol in ALL_WATCHLIST:

    price = get_live_price(
        symbol
    )

    print(
        symbol,
        price
    )