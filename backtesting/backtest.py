def run_backtest(
    prices,
    buy_price,
    sell_price
):
    """
    Sadə backtest.
    """

    total_trades = 0
    winning_trades = 0
    losing_trades = 0

    for price in prices:

        if price >= sell_price:

            winning_trades += 1
            total_trades += 1

        elif price <= buy_price:

            losing_trades += 1
            total_trades += 1

    win_rate = 0

    if total_trades > 0:

        win_rate = (
            winning_trades /
            total_trades
        ) * 100

    return {
        "total_trades": total_trades,
        "winning_trades": winning_trades,
        "losing_trades": losing_trades,
        "win_rate": round(win_rate, 2)
    }