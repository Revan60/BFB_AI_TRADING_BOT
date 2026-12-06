import yfinance as yf


def get_live_price(symbol):
    """
    Real bazar qiymətini qaytarır.
    """

    try:

        stock = yf.Ticker(
            symbol
        )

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