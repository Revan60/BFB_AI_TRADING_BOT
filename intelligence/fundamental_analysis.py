from data.news_collector import get_latest_news_signal
from database.db import get_connection


# BFB şirkətləri üzrə ilkin fundamental profillər (dividend və maliyyə dayanıqlığı)
FUNDAMENTAL_PROFILES = {
    "ABB": {"dividend_yield": 8.5, "pe_ratio": 5.2, "stability": "HIGH"},
    "PASHA": {"dividend_yield": 6.0, "pe_ratio": 7.8, "stability": "HIGH"},
    "KAPITAL_BANK": {"dividend_yield": 9.2, "pe_ratio": 4.9, "stability": "HIGH"},
    "ABB_BOND": {"dividend_yield": 10.0, "pe_ratio": 0.0, "stability": "VERY_HIGH"},
    "MOF_BOND": {"dividend_yield": 9.5, "pe_ratio": 0.0, "stability": "VERY_HIGH"},
    "CBAR_BILL": {"dividend_yield": 7.5, "pe_ratio": 0.0, "stability": "VERY_HIGH"},
}


def analyze_fundamentals(symbol):
    """
    Şirkətin fundamental göstəricilərini və rəsmi xəbər fonunu təhlil edir.
    """
    profile = FUNDAMENTAL_PROFILES.get(symbol, {"dividend_yield": 0.0, "pe_ratio": 15.0, "stability": "MEDIUM"})
    news_signal = get_latest_news_signal()

    # Bazadan son xəbərlərdə simvolun adını axtar
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT message FROM system_logs
        WHERE source = 'NEWS_COLLECTOR' AND message LIKE ?
        ORDER BY timestamp DESC LIMIT 3
    """, (f"%{symbol}%",))
    recent_news = cursor.fetchall()
    conn.close()

    score = 0.0
    notes = []

    if profile["stability"] in ("HIGH", "VERY_HIGH"):
        score += 0.3
        notes.append(f"Maliyyə dayanıqlığı yüksəkdir ({profile['stability']}).")

    if profile["dividend_yield"] >= 7.0:
        score += 0.3
        notes.append(f"Yüksək dividend/gəlirlilik göstəricisi ({profile['dividend_yield']}%).")

    if news_signal == "BULLISH":
        score += 0.4
        notes.append("Rəsmi xəbər fonu müsbətdir.")
    elif news_signal == "BEARISH":
        score -= 0.5
        notes.append("Rəsmi xəbər fonu mənfidir.")
    else:
        notes.append("Rəsmi xəbər fonu neytraldır.")

    if recent_news:
        notes.append(f"Şirkət haqqında {len(recent_news)} yeni bazar xəbəri qeydə alınıb.")

    return {
        "symbol": symbol,
        "fundamental_score": round(score, 2),
        "news_signal": news_signal,
        "dividend_yield": profile["dividend_yield"],
        "stability": profile["stability"],
        "summary": " ".join(notes)
    }
