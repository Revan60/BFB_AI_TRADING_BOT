from intelligence.technical_analysis import analyze_technicals
from intelligence.fundamental_analysis import analyze_fundamentals
from intelligence.scenario_simulator import simulate_scenarios
from intelligence.decision_logger import log_decision


def evaluate_stock(symbol, price_history, risk_status="ACTIVE"):
    """
    Texniki analiz, fundamental analiz və 3-ssenarili simulyasiyanı birləşdirərək
    yekun BUY / HOLD / SELL / NO TRADE qərarını verir və Azərbaycan dilində izah edir.
    """
    if not price_history or len(price_history) < 5:
        reason = f"{symbol} üçün kifayət qədər tarixi qiymət məlumatı yoxdur."
        log_decision(symbol, "NO DATA", 0.0, reason, risk_status=risk_status)
        return {
            "symbol": symbol,
            "decision": "NO DATA",
            "confidence": 0.0,
            "reason": reason
        }

    technicals = analyze_technicals(price_history)
    fundamentals = analyze_fundamentals(symbol)
    sim = simulate_scenarios(symbol, technicals, fundamentals)

    rsi = technicals["rsi"]
    macd = technicals["macd"]
    ema = technicals["ema"]
    current_price = technicals["current_price"]
    news_signal = fundamentals["news_signal"]
    best_scenario = sim["best_scenario"]
    rr_ratio = sim["risk_reward_ratio"]
    win_prob = sim["win_probability"]

    # 1. Risk Kilidi Yoxlanışı (Qızıl Qayda)
    if risk_status == "LOCKED":
        reason = (
            f"Risk Kilidi AKTİVDİR (5% dinamik drawdown həddi). "
            f"{symbol} üçün yeni alış əməliyyatı bloklandı."
        )
        log_decision(symbol, "NO TRADE", 100.0, reason, rsi, macd, news_signal, risk_status)
        return {
            "symbol": symbol,
            "decision": "NO TRADE",
            "confidence": 100.0,
            "reason": reason,
            "technicals": technicals,
            "simulation": sim
        }

    # 2. Optimal BUY Şərtləri:
    # - Optimist (BULLISH) ssenari və ya güclü texniki alış siqnalı
    # - Minimum 1:2 Risk/Gəlir nisbəti (rr_ratio >= 2.0)
    # - Mənfi xəbər fonunun olmaması
    if (
        (best_scenario == "BULLISH" or rsi <= 42)
        and rr_ratio >= 2.0
        and news_signal != "BEARISH"
        and rsi < 68
    ):
        confidence = min(95.0, max(55.0, win_prob + (10 if macd > 0 else 0)))
        reason = (
            f"BUY QƏRARI: {symbol} üzrə Optimist (Bullish) ssenari üstünlük təşkil edir "
            f"(Ehtimal: {sim['bullish_prob']}%, Hədəf: {sim['bullish_target']} AZN). "
            f"Risk/Gəlir nisbəti 1:{rr_ratio} tələbini ödəyir. "
            f"RSI={rsi}, MACD={macd}. {fundamentals['summary']}"
        )
        decision = "BUY"

    # 3. SELL Şərtləri:
    # - Pessimist (BEARISH) ssenari üstünlüyü və ya RSI həddindən artıq alış zonası (>= 70)
    elif (
        best_scenario == "BEARISH"
        or rsi >= 70
        or (news_signal == "BEARISH" and current_price < ema)
    ):
        confidence = min(95.0, max(60.0, sim["bearish_prob"] + (15 if rsi >= 70 else 0)))
        reason = (
            f"SELL QƏRARI: {symbol} üzrə Pessimist (Bearish) ssenari və ya qızma müşahidə edilir "
            f"(RSI={rsi}, Pessimist Ehtimal: {sim['bearish_prob']}%, "
            f"Risk Hədəfi: {sim['bearish_target']} AZN). Kapitalı qorumaq üçün satış tövsiyə olunur."
        )
        decision = "SELL"

    # 4. HOLD Şərtləri:
    else:
        confidence = max(50.0, sim["sideways_prob"])
        reason = (
            f"HOLD QƏRARI: {symbol} hazırda {best_scenario} ssenarisindədir "
            f"(Risk/Gəlir=1:{rr_ratio}, RSI={rsi}, MACD={macd}). "
            f"Minimum 1:2 gəlir/risk və ya güclü siqnal formalaşana qədər gözlənilir."
        )
        decision = "HOLD"

    log_decision(symbol, decision, confidence, reason, rsi, macd, news_signal, risk_status)

    return {
        "symbol": symbol,
        "decision": decision,
        "confidence": round(confidence, 1),
        "reason": reason,
        "technicals": technicals,
        "fundamentals": fundamentals,
        "simulation": sim
    }
