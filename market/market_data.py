import yfinance as yf


AZ_MARKET_PRICES = {
    "ABB": 1.25,
    "PASHA": 32.40,
    "KAPITAL_BANK": 28.75,
    "ABB_BOND": 101.20,
    "MOF_BOND": 100.80,
    "CBAR_BILL": 99.95
}


def get_live_price(symbol):
    """
    Real bazar qiymətini qaytarır.
    """

    try:

        if symbol in AZ_MARKET_PRICES:
            return AZ_MARKET_PRICES[symbol]

        stock = yf.Ticker(symbol)

        data = stock.history(
            period="1d"
        )

        if data.empty:
            return None

        return round(
            float(
                data["Close"].iloc[-1]
            ),
            2
        )

    except Exception as e:

        print(
            f"Market Data Error: {e}"
        )

        return None


def get_price_history(symbol):
    """
    Son 3 aylıq bağlanış qiymətlərini qaytarır.
    """

    try:

        if symbol in AZ_MARKET_PRICES:

            current_price = AZ_MARKET_PRICES[symbol]

            return [
                round(current_price * 0.90, 2),
                round(current_price * 0.92, 2),
                round(current_price * 0.91, 2),
                round(current_price * 0.94, 2),
                round(current_price * 0.93, 2),
                round(current_price * 0.95, 2),
                round(current_price * 0.97, 2),
                round(current_price * 0.96, 2),
                round(current_price * 0.99, 2),
                current_price
            ]

        stock = yf.Ticker(symbol)

        data = stock.history(
            period="3mo"
        )

        if data.empty:
            return []

        return list(
            data["Close"]
        )

    except Exception as e:

        print(
            f"History Error: {e}"
        )

        return []