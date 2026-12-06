from database.account import (
    get_account_info,
    update_balance
)

from trading.portfolio import create_position
from trading.trade_history import (
    record_trade
)

from database.db import get_connection

from risk.risk_manager import (
    calculate_drawdown_limit,
    check_risk_lock
)


def buy_stock(symbol, quantity, price):

    balance, mode = get_account_info()

    limit = calculate_drawdown_limit(
        balance
    )

    risk_lock = check_risk_lock(
        balance,
        limit
    )

    if risk_lock:

        print(
            "Risk Kilidi Aktivdir. Alış qadağandır."
        )

        return False

    total_cost = quantity * price

    if balance < total_cost:
        print("Balans kifayət etmir.")
        return

    new_balance = balance - total_cost

    update_balance(new_balance)

    create_position(
        symbol,
        quantity,
        price
    )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO trades
    (symbol, trade_type, quantity, price)
    VALUES
    (?, ?, ?, ?)
    """, (
        symbol,
        "BUY",
        quantity,
        price
    ))

    conn.commit()
    conn.close()

    record_trade(
        "BUY",
        symbol,
        quantity,
        price
    )

    print(
        f"{symbol} alındı. Yeni balans: {new_balance}"
    )

    return True