from config import REAL_TRADING_ENABLED
from database.db import log_system_event


def execute_real_trade(symbol, decision, quantity, price):
    """
    Mərhələ 11 — Real Broker Ticarət Mühərriki (Gələcək broker inteqrasiyası üçün şablon).
    Qızıl Qayda: 48 saatlıq Demo Sınağı və istifadəçi təsdiqi olmadan real əməliyyat qadağandır.
    """
    if not REAL_TRADING_ENABLED:
        log_system_event(
            "WARNING",
            "REAL_ENGINE",
            f"Real ticarət bloklandı ({symbol} {decision}): REAL_TRADING_ENABLED=False."
        )
        return {
            "success": False,
            "message": "Real ticarət rejimi deaktivdir. Yalnız DEMO rejim aktivdir."
        }

    # Broker API qoşulduqda burada real əqd icra ediləcək
    return {
        "success": False,
        "message": "Broker API hələ qoşulmayıb (Mərhələ 11)."
    }
