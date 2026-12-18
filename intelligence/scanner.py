from data.real_market_data import (
    fetch_bfb_prices,
    get_latest_price,
    get_price_history_from_db,
)
from data.data_validator import validate_market_data
from market.watchlist import BFB_WATCHLIST
from risk.risk_manager import get_risk_status
from trading.portfolio import get_current_capital
from intelligence.ai_engine import evaluate_stock
from database.db import log_system_event

import time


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

    for symbol in BFB_WATCHLIST:
        db_price = get_latest_price(symbol)

        # Yalnız BFB bazasından gələn real məlumat istifadə olunur.
        # Xarici/fallback məlumat mənbələri qadağandır.
        if db_price is None:
            results[symbol] = {
                "price": 0,
                "risk_status": risk_status,
                "current_capital": round(current_capital, 2),
                "decision": "NO DATA",
                "reason": "BFB bazar məlumatı tapılmadı (DB boşdur). Etibarsız məlumatla ticarət bloklandı."
            }
            log_system_event("WARNING", "SCANNER", f"MARKET_DATA_INVALID | {symbol} | BFB bazasında məlumat yoxdur.")
            continue

        is_valid, val_msg = validate_market_data(symbol)

        if not is_valid:
            results[symbol] = {
                "price": 0,
                "risk_status": risk_status,
                "current_capital": round(current_capital, 2),
                "decision": "NO DATA",
                "reason": f"Bazar məlumatı etibarsızdır: {val_msg}. Etibarsız məlumatla ticarət bloklandı."
            }
            log_system_event("WARNING", "SCANNER", f"MARKET_DATA_INVALID | {symbol} | {val_msg}")
            continue

        price = db_price
        history = get_price_history_from_db(symbol, limit=30)

        if len(history) < 5:
            results[symbol] = {
                "price": price,
                "risk_status": risk_status,
                "current_capital": round(current_capital, 2),
                "decision": "NO DATA",
                "reason": f"Kifayət qədər tarixi qiymət məlumatı yoxdur (yalnız {len(history)} qeyd)."
            }
            log_system_event("WARNING", "SCANNER", f"MARKET_DATA_INVALID | {symbol} | Tarixi məlumat natamam: {len(history)} qeyd.")
            continue

        log_system_event("INFO", "SCANNER", f"AI_ANALYSIS_STARTED | {symbol} | Qiymət={price} AZN")

        evaluation = evaluate_stock(symbol, history, risk_status=risk_status)

        decision = evaluation["decision"]
        if decision == "HOLD":
            log_system_event("INFO", "SCANNER", f"AI_DECISION_HOLD | {symbol} | Səbəb: {evaluation['reason']}")
        else:
            log_system_event("INFO", "SCANNER", f"AI_DECISION_CREATED | {symbol} | Qərar: {decision}")

        results[symbol] = {
            "price": price,
            "rsi": evaluation.get("technicals", {}).get("rsi"),
            "macd": evaluation.get("technicals", {}).get("macd"),
            "best_scenario": evaluation.get("simulation", {}).get("best_scenario"),
            "risk_reward_ratio": evaluation.get("simulation", {}).get("risk_reward_ratio"),
            "confidence": evaluation.get("confidence", 0.0),
            "risk_status": risk_status,
            "current_capital": round(current_capital, 2),
            "decision": decision,
            "reason": evaluation["reason"]
        }

    return results
