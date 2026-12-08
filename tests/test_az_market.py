from market.az_market import (
    get_az_market_data
)

data = get_az_market_data()

for symbol, info in data.items():

    print(
        f"{symbol} -> "
        f"{info['status']}"
    )
