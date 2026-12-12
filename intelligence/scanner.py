from data.real_market_data import (
    fetch_bfb_prices,
    get_latest_price,
    get_price_history_from_db
)
from data.data_validator import validate_market_data
from market.market_data import get_live_price, get_price_history
from market.watchlist import ALL_WATCHLIST
from risk.risk_manager import get_risk_status
from trading.portfolio import get_current_capital
from intelligence.ai_engine import evaluate_stock


def scan_market(use_live_bfb=True):
    """
    Bütün izlənilən səhmləri fasiləsiz skan edir:
    1. BFB canlı qiymətlərini yeniləyir.
    2. Məlumat etibarlılığını (Data Validator) yoxlayır.
    3. Dinamik risk statusunu yoxlayır.
    4. Hər səhm üçün AI mühərriki + 3 ssenarili simulyasiyanı işə salır.
    """
    if use_live_bfb:
        fetch_bfb_prices()

    results = {}
    current_capital = get_current_capital()
    risk_status = get_risk_status(current_capital)

    for symbol in ALL_WATCHLIST:
        # Əvvəlcə real DB məlumatını yoxla, kifayət deyilsə fallback istifadə et
        db_price = get_latest_price(symbol)
        is_valid, val_msg = validate_market_data(symbol) if db_price is not None else (False, "DB boşdur")

        if is_valid:
            price = db_price
            history = get_price_history_from_db(symbol, limit=30)
            if len(history) < 10:
                fallback_hist = get_price_history(symbol)
                history = fallback_hist if fallback_hist else history
        else:
            price = get_live_price(symbol)
            history = get_price_history(symbol)

        if not history or len(history) < 5 or price is None:
            results[symbol] = {
                "price": price or 0,
                "risk_status": risk_status,
                "current_capital": round(current_capital, 2),
                "decision": "NO DATA",
                "reason": f"Kifayət qədər etibarlı bazar məlumatı yoxdur ({val_msg})."
            }
            continue

        evaluation = evaluate_stock(symbol, history, risk_status=risk_status)

        results[symbol] = {
            "price": price,
            "rsi": evaluation.get("technicals", {}).get("rsi"),
            "macd": evaluation.get("technicals", {}).get("macd"),
            "best_scenario": evaluation.get("simulation", {}).get("best_scenario"),
            "risk_reward_ratio": evaluation.get("simulation", {}).get("risk_reward_ratio"),
            "confidence": evaluation.get("confidence", 0.0),
            "risk_status": risk_status,
            "current_capital": round(current_capital, 2),
            "decision": evaluation["decision"],
            "reason": evaluation["reason"]
        }

    return results
