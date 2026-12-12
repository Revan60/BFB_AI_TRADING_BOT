from market.market_data import (
    get_live_price,
    get_price_history
)

from market.watchlist import (
    ALL_WATCHLIST
)

from indicators.rsi import (
    calculate_rsi
)

from indicators.macd import (
    calculate_macd
)

from indicators.decision_engine import (
    make_decision
)

from risk.risk_manager import (
    get_risk_status
)

from trading.portfolio import (
    get_current_capital
)


def scan_market():

    results = {}

    current_capital = get_current_capital()

    risk_status = get_risk_status(
        current_total_capital=current_capital
    )

    for symbol in ALL_WATCHLIST:

        price = get_live_price(symbol)

        history = get_price_history(symbol)

        if len(history) < 10:

            results[symbol] = {
                "price": price,
                "risk_status": risk_status,
                "current_capital": round(current_capital, 2),
                "decision": "NO DATA"
            }

            continue

        rsi = calculate_rsi(history)

        macd = calculate_macd(history)

        decision = make_decision(
            rsi=rsi,
            macd=macd,
            risk_status=risk_status
        )

        results[symbol] = {
            "price": price,
            "rsi": rsi,
            "macd": macd,
            "risk_status": risk_status,
            "current_capital": round(current_capital, 2),
            "decision": decision
        }

    return results