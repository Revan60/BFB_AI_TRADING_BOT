def get_strategy_signal(
    rsi,
    current_price,
    ema
):

    if rsi < 30 and current_price > ema:
        return "BUY"

    if rsi > 70 and current_price < ema:
        return "SELL"

    return "HOLD"