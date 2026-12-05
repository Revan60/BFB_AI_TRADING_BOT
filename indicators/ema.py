def calculate_ema(prices):

    multiplier = 2 / (len(prices) + 1)

    ema = prices[0]

    for price in prices[1:]:

        ema = (
            price - ema
        ) * multiplier + ema

    return round(ema, 2)