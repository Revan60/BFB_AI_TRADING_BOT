def get_rsi_signal(rsi):

    if rsi >= 70:
        return "SELL"

    if rsi <= 30:
        return "BUY"

    return "HOLD"