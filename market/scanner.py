from market.market_data import (
    get_live_price
)

from market.watchlist import (
    ALL_WATCHLIST
)


def scan_market():

    results = {}

    for symbol in ALL_WATCHLIST:

        price = get_live_price(
            symbol
        )

        results[symbol] = price

    return results