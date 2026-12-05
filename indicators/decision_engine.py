def make_decision(
    rsi,
    macd,
    risk_status
):

    if risk_status == "LOCKED":
        return "NO TRADE"

    if rsi < 30 and macd > 0:
        return "BUY"

    if rsi > 70 and macd < 0:
        return "SELL"

    return "HOLD"