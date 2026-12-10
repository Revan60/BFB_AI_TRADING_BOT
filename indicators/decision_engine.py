def make_decision(
    rsi,
    macd,
    risk_status,
    news_signal="NEUTRAL"
):

    if risk_status == "LOCKED":
        return "NO TRADE"

    if (
        rsi < 30 and
        macd > 0 and
        news_signal != "BEARISH"
    ):
        return "BUY"

    if (
        rsi > 70 and
        macd < 0 and
        news_signal != "BULLISH"
    ):
        return "SELL"

    return "HOLD"