from database.account import (
    get_account_info,
    update_balance
)

from trading.portfolio import create_position
from database.db import get_connection


def buy_stock(symbol, quantity, price):

    balance, mode = get_account_info()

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

    print(
        f"{symbol} alındı. Yeni balans: {new_balance}"
    )
