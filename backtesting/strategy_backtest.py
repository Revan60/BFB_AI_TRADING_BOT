from indicators.rsi import calculate_rsi


def run_strategy_backtest(prices):

    buy_signals = 0
    sell_signals = 0

    for i in range(5, len(prices) + 1):

        window = prices[:i]

        rsi = calculate_rsi(window)

        if rsi < 30:
            buy_signals += 1

        elif rsi > 70:
            sell_signals += 1

    return {
        "buy_signals": buy_signals,
        "sell_signals": sell_signals
    }