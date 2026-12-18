import yfinance as yf


def get_live_price(symbol):
    """
    Real bazar qiymətini qaytarır.
    Yalnız yfinance (dövlət dışı səmbolər üçün) və ya bazadən gələn real BFB qiymətindən istifadə olunur.
    Süni / hardcoded qiymət qaytarmır.
    """

    try:
        stock = yf.Ticker(symbol)
        data = stock.history(period="1d")
        if data.empty:
            return None
        return round(float(data["Close"].iloc[-1]), 2)
    except Exception as e:
        print(f"Market Data Error: {e}")
        return None


def get_price_history(symbol):
    """
    Son 3 aylıq bağlanış qiymətlərini qaytarır.
    Yalnız real tarixçə məcburi — süni qiymət générasiyası qadağandır.
    """
    try:
        stock = yf.Ticker(symbol)
        data = stock.history(period="3mo")
        if data.empty:
            return []
        return list(data["Close"])
    except Exception as e:
        print(f"History Error: {e}")
        return []