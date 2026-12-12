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

from risk.stop_loss import calculate_stop_loss
from risk.take_profit import calculate_take_profit

from trading.order_manager import (
    calculate_leg_commission,
    calculate_round_trip_commission,
    calculate_risk_reward,
    calculate_net_rr,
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

    # Beynəlxalq komissiya (Mərhələ 10): satış ayağı + əvvəlki alış ayağı = round-trip
    exit_commission = calculate_leg_commission(quantity * price)
    entry_commission = calculate_leg_commission(quantity * average_price)
    round_trip_commission = round(exit_commission + entry_commission, 4)

    pnl_gross = (
        price - average_price
    ) * quantity
    pnl = pnl_gross - round_trip_commission

    # Alış anındakı SL/TP-dən Net R:R (satış qiyməti ilə deyil — qərar anı dəyəri)
    sl_price = calculate_stop_loss(average_price)
    tp_price = calculate_take_profit(average_price)
    gross_rr = calculate_risk_reward(average_price, sl_price, tp_price)
    net_rr = calculate_net_rr(
        average_price, sl_price, tp_price,
        quantity=quantity, round_trip_commission=round_trip_commission,
    )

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

    # Satış ayağı komissiyası çıxılır; alış ayağı artıq alışda çıxılıb
    income = quantity * price - exit_commission

    new_balance = (
        balance + income
    )

    cursor.execute("""
    UPDATE account_state
    SET balance = ?
    WHERE id = 1
    """, (new_balance,))

    # trades.commission: satış ayağı komissiyası (BUY-da alış ayağı ayrıca saxlanılıb və çıxılıb;
    # SUM(trades.commission) = real ödənilmiş ümumi komissiya — cüt sayılma yoxdur. PnL isə
    # round-trip üzərindən hesablanır, yəni hər iki ayaq düşülmüş vəziyyətdədir.)
    cursor.execute("""
    INSERT INTO trades
    (
        symbol,
        trade_type,
        quantity,
        price,
        pnl,
        commission,
        gross_rr,
        net_rr
    )
    VALUES
    (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        symbol,
        "SELL",
        quantity,
        price,
        pnl,
        exit_commission,
        gross_rr,
        net_rr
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
        f"Komissiya={exit_commission:.4f} | "
        f"RoundTrip={round_trip_commission:.4f} | "
        f"NetRR={net_rr:.2f} | "
        f"PnL={pnl:.2f}"
    )

    send_telegram_message(
        f"""
🔴 SELL

Səhm: {symbol}
Miqdar: {quantity}
Qiymət: {price} AZN

Komissiya: {exit_commission:.4f} AZN
Round-Trip Komissiya: {round_trip_commission:.4f} AZN

Gross R:R: {gross_rr:.2f}
Net R:R: {net_rr:.2f}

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