from market.market_data import (
    get_price_history
)

prices = get_price_history(
    "AAPL"
)

print(prices)
print(
    f"Qiymət sayı: {len(prices)}"
)