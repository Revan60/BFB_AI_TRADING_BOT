from market.bfb_market import (
    get_all_bfb_stocks
)


stocks = get_all_bfb_stocks()

print(f"Tapılan səhmlər: {len(stocks)}")
print("-" * 50)

for stock in stocks:

    print(
        f"{stock['ticker']} | "
        f"{stock['company']} | "
        f"{stock['price']}"
    )