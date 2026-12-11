from market.scanner import (
    scan_market
)

results = scan_market()

for symbol, data in results.items():

    print("\n", symbol)
    
    for key, value in data.items():
        print(f"{key}: {value}")