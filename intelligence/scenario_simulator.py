import random
from database.db import get_connection


def simulate_scenarios(symbol, technicals, fundamentals, iterations=200):
    """
    Texniki indikatorlar və fundamental/xəbər fonu əsasında
    3 əsas qrafik ssenarisini (Optimist/Bullish, Neytral/Sideways, Pessimist/Bearish) simulyasiya edir.
    """
    current_price = technicals["current_price"]
    atr = technicals.get("atr", 0.0)
    rsi = technicals.get("rsi", 50.0)
    macd = technicals.get("macd", 0.0)
    support = technicals.get("support", current_price * 0.95)
    resistance = technicals.get("resistance", current_price * 1.05)

    fund_score = fundamentals.get("fundamental_score", 0.0)
    news_signal = fundamentals.get("news_signal", "NEUTRAL")

    # Volatillik bazası (ATR sıfırdırsa qiymətin 2%-i götürülür)
    volatility = atr if atr > 0 else max(current_price * 0.02, 0.01)

    # Trend meyli (drift)
    drift = 0.0
    if rsi < 40:
        drift += 0.35
    elif rsi > 65:
        drift -= 0.35

    if macd > 0:
        drift += 0.25
    elif macd < 0:
        drift -= 0.25

    drift += fund_score * 0.5
    if news_signal == "BULLISH":
        drift += 0.3
    elif news_signal == "BEARISH":
        drift -= 0.3

    # Monte Carlo simulyasiyası (gələcək 5 dövr üçün)
    bullish_outcomes = []
    sideways_outcomes = []
    bearish_outcomes = []

    for _ in range(iterations):
        sim_price = current_price
        for _ in range(5):
            shock = random.gauss(drift * 0.25, 1.0) * volatility
            sim_price = max(0.01, sim_price + shock)

        pct_change = (sim_price - current_price) / current_price
        if pct_change >= 0.03:
            bullish_outcomes.append(sim_price)
        elif pct_change <= -0.02:
            bearish_outcomes.append(sim_price)
        else:
            sideways_outcomes.append(sim_price)

    bull_prob = round((len(bullish_outcomes) / iterations) * 100, 1)
    side_prob = round((len(sideways_outcomes) / iterations) * 100, 1)
    bear_prob = round((len(bearish_outcomes) / iterations) * 100, 1)

    # Ssenari hədəf qiymətləri
    bullish_target = round(
        sum(bullish_outcomes) / len(bullish_outcomes), 2
    ) if bullish_outcomes else round(max(resistance, current_price + 2 * volatility), 2)

    sideways_target = round(
        sum(sideways_outcomes) / len(sideways_outcomes), 2
    ) if sideways_outcomes else round(current_price, 2)

    bearish_target = round(
        sum(bearish_outcomes) / len(bearish_outcomes), 2
    ) if bearish_outcomes else round(min(support, max(0.01, current_price - volatility)), 2)

    # Ən ehtimallı ssenari
    if bull_prob >= side_prob and bull_prob >= bear_prob:
        best_scenario = "BULLISH"
        win_probability = bull_prob
    elif bear_prob > bull_prob and bear_prob >= side_prob:
        best_scenario = "BEARISH"
        win_probability = bear_prob
    else:
        best_scenario = "SIDEWAYS"
        win_probability = side_prob

    # Risk / Gəlir nisbəti (Reward / Risk)
    potential_reward = max(0.0, bullish_target - current_price)
    potential_risk = max(0.01, current_price - bearish_target)
    risk_reward_ratio = round(potential_reward / potential_risk, 2)

    # Nəticəni bazaya (simulations cədvəlinə) yaz
    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO simulations
            (symbol, current_price, bullish_target, sideways_target, bearish_target,
             best_scenario, win_probability, risk_reward_ratio)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            symbol, current_price, bullish_target, sideways_target, bearish_target,
            best_scenario, win_probability, risk_reward_ratio
        ))
        conn.commit()
        conn.close()
    except Exception:
        pass

    return {
        "symbol": symbol,
        "current_price": current_price,
        "bullish_target": bullish_target,
        "sideways_target": sideways_target,
        "bearish_target": bearish_target,
        "bullish_prob": bull_prob,
        "sideways_prob": side_prob,
        "bearish_prob": bear_prob,
        "best_scenario": best_scenario,
        "win_probability": win_probability,
        "risk_reward_ratio": risk_reward_ratio
    }
