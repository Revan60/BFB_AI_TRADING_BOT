import math


def calculate_sma(prices, period=14):
    """Sadə Hərəkətli Orta (Simple Moving Average)."""
    if len(prices) < period:
        return round(sum(prices) / len(prices), 2) if prices else 0
    return round(sum(prices[-period:]) / period, 2)


def calculate_ema(prices, period=12):
    """Eksponensial Hərəkətli Orta (Exponential Moving Average)."""
    if not prices:
        return 0
    if len(prices) < period:
        period = len(prices)
    multiplier = 2 / (period + 1)
    ema = prices[0]
    for price in prices[1:]:
        ema = (price - ema) * multiplier + ema
    return round(ema, 2)


def calculate_rsi(prices, period=14):
    """Nisbi Güc İndeksi (RSI)."""
    if len(prices) < 2:
        return 50.0

    gains = []
    losses = []

    for i in range(1, len(prices)):
        change = prices[i] - prices[i - 1]
        if change > 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))

    recent_gains = gains[-period:]
    recent_losses = losses[-period:]

    avg_gain = sum(recent_gains) / len(recent_gains) if recent_gains else 0
    avg_loss = sum(recent_losses) / len(recent_losses) if recent_losses else 0

    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return round(rsi, 2)


def calculate_macd(prices):
    """Hərəkətli Ortaların Yaxınlaşması/Uzaqlaşması (MACD)."""
    if len(prices) < 5:
        return 0.0
    short_ema = calculate_ema(prices, period=12)
    long_ema = calculate_ema(prices, period=26)
    return round(short_ema - long_ema, 4)


def calculate_bollinger_bands(prices, period=20, num_std=2):
    """Bollinger Bandları (Yuxarı, Orta, Aşağı)."""
    if not prices:
        return 0, 0, 0
    if len(prices) < period:
        period = len(prices)

    recent = prices[-period:]
    sma = sum(recent) / period
    variance = sum((p - sma) ** 2 for p in recent) / period
    std_dev = math.sqrt(variance)

    upper = round(sma + (num_std * std_dev), 2)
    middle = round(sma, 2)
    lower = round(sma - (num_std * std_dev), 2)

    return upper, middle, lower


def calculate_atr(prices, period=14):
    """Orta Həqiqi Diapazon (Average True Range) — sadələşdirilmiş bağlanış qiymətləri ilə."""
    if len(prices) < 2:
        return 0.0
    ranges = [abs(prices[i] - prices[i - 1]) for i in range(1, len(prices))]
    recent = ranges[-period:]
    return round(sum(recent) / len(recent), 4) if recent else 0.0


def find_support_resistance(prices):
    """Sadə dəstək (Support) və müqavimət (Resistance) səviyyələri."""
    if not prices:
        return 0.0, 0.0
    support = round(min(prices), 2)
    resistance = round(max(prices), 2)
    return support, resistance


def analyze_technicals(prices):
    """Bütün texniki indikatorları hesablayıb lüğət (dict) qaytarır."""
    if not prices or len(prices) < 2:

        current_price = prices[-1] if prices else 0
        return {
            "current_price": current_price,
            "rsi": 50.0,
            "macd": 0.0,
            "ema": current_price,
            "sma": current_price,
            "bb_upper": current_price,
            "bb_middle": current_price,
            "bb_lower": current_price,
            "atr": 0.0,
            "support": current_price,
            "resistance": current_price
        }
        current_price = prices[-1] if prices else 0
        return {
            "current_price": current_price,
            "rsi": 50.0,
            "macd": 0.0,
            "ema": current_price,
            "sma": current_price,
            "bb_upper": current_price,
            "bb_middle": current_price,
            "bb_lower": current_price,
            "atr": 0.0,
            "support": current_price,
            "resistance": current_price
        }

    current_price = prices[-1]
    rsi = calculate_rsi(prices)
    macd = calculate_macd(prices)
    ema = calculate_ema(prices)
    sma = calculate_sma(prices)
    bb_upper, bb_middle, bb_lower = calculate_bollinger_bands(prices)
    atr = calculate_atr(prices)
    support, resistance = find_support_resistance(prices)

    return {
        "current_price": current_price,
        "rsi": rsi,
        "macd": macd,
        "ema": ema,
        "sma": sma,
        "bb_upper": bb_upper,
        "bb_middle": bb_middle,
        "bb_lower": bb_lower,
        "atr": atr,
        "support": support,
        "resistance": resistance
    }
