from database.account import get_account_info
from database.db import get_connection

from trading.trade_history import (
    record_trade
)

from notifications.telegram_bot import (
    send_telegram_message
)

from logs.logger import (
    write_log
)


def sell_stock(symbol, quantity, price):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, quantity, average_price
    FROM portfolio
    WHERE symbol = ?
    LIMIT 1
    """, (symbol,))

    position = cursor.fetchone()

    if position is None:

        write_log(
            f"SELL FAILED - {symbol} NOT FOUND"
        )

        print(
            "Bu səhm portfeldə yoxdur."
        )

        conn.close()

        return False

    position_id = position[0]
    current_quantity = position[1]
    average_price = position[2]

    if quantity > current_quantity:

        write_log(
            f"SELL FAILED - {symbol} INSUFFICIENT SHARES"
        )

        print(
            "Kifayət qədər səhm yoxdur."
        )

        conn.close()

        return False

    pnl = (
        price - average_price
    ) * quantity

    remaining_quantity = (
        current_quantity -
        quantity
    )

    if remaining_quantity == 0:

        cursor.execute("""
        DELETE FROM portfolio
        WHERE id = ?
        """, (position_id,))

    else:

        cursor.execute("""
        UPDATE portfolio
        SET quantity = ?
        WHERE id = ?
        """, (
            remaining_quantity,
            position_id
        ))

    balance, _mode = get_account_info()

    income = quantity * price

    new_balance = (
        balance + income
    )

    cursor.execute("""
    UPDATE account_state
    SET balance = ?
    WHERE id = 1
    """, (new_balance,))

    cursor.execute("""
    INSERT INTO trades
    (
        symbol,
        trade_type,
        quantity,
        price,
        pnl
    )
    VALUES
    (?, ?, ?, ?, ?)
    """, (
        symbol,
        "SELL",
        quantity,
        price,
        pnl
    ))

    conn.commit()
    conn.close()

    record_trade(
        "SELL",
        symbol,
        quantity,
        price
    )

    write_log(
        f"SELL {symbol} "
        f"{quantity} lot "
        f"{price} AZN | "
        f"PnL={pnl:.2f}"
    )

    send_telegram_message(
        f"""
🔴 SELL

Səhm: {symbol}
Miqdar: {quantity}
Qiymət: {price} AZN

PnL:
{pnl:.2f} AZN

Yeni Balans:
{new_balance:.2f} AZN
"""
    )

    print(
        f"{symbol} satıldı."
    )

    print(
        f"PnL: {pnl:.2f} AZN"
    )

    return True