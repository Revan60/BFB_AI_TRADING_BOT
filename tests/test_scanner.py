from market.scanner import (
    scan_market
)

data = scan_market()

for symbol, price in data.items():

    print(
        symbol,
        ":",
        price
    )