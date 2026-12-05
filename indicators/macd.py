def calculate_macd(prices):

    short_period = prices[-5:]
    long_period = prices[-10:]

    short_ema = sum(short_period) / len(short_period)

    long_ema = sum(long_period) / len(long_period)

    macd = short_ema - long_ema

    return round(macd, 2)