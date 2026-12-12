from database.account import (
    get_account_info,
    update_balance
)

from notifications.telegram_bot import (
    send_telegram_message
)

from risk.stop_loss import (
    calculate_stop_loss
)

from risk.take_profit import (
    calculate_take_profit
)

from trading.portfolio import (
    create_position,
    calculate_position_value
)

from trading.trade_history import (
    record_trade
)

from database.db import (
    get_connection
)

from risk.risk_manager import (
    check_risk_lock
)

from trading.order_manager import (
    calculate_leg_commission,
    calculate_round_trip_commission,
    calculate_risk_reward,
    calculate_net_rr,
)

from logs.logger import (
    write_log
)


def buy_stock(symbol, quantity, price):

    balance, _mode = get_account_info()

    portfolio_value = (
        calculate_position_value()
    )

    current_capital = (
        balance +
        portfolio_value
    )

    risk_lock = check_risk_lock(
        current_capital
    )

    if risk_lock:

        write_log(
            "RISK LOCK - BUY BLOCKED"
        )

        print(
            "Risk Kilidi Aktivdir. Alış qadağandır."
        )

        send_telegram_message(
            "⚠️ Risk Kilidi Aktivdir. BUY əməliyyatı bloklandı."
        )

        return False

    total_cost = quantity * price

    # Beynəlxalq komissiya (Mərhələ 10): alış ayağı = max(total * rate, min_fee)
    commission = calculate_leg_commission(total_cost)

    if balance < total_cost + commission:

        write_log(
            f"BUY FAILED - {symbol} - Insufficient Balance"
        )

        print(
            "Balans kifayət etmir."
        )

        send_telegram_message(
            "❌ BUY əməliyyatı uğursuz oldu. Balans kifayət etmir."
        )

        return False

    new_balance = (
        balance - total_cost - commission
    )

    stop_loss = calculate_stop_loss(
        price
    )

    take_profit = calculate_take_profit(
        price
    )

    # Round-trip komissiya və Net R:R (Mərhələ 10) — alış anında hesablanır və saxlanılır
    round_trip_commission = calculate_round_trip_commission(
        total_cost, take_profit * quantity
    )
    gross_rr = calculate_risk_reward(price, stop_loss, take_profit)
    net_rr = calculate_net_rr(
        price, stop_loss, take_profit,
        quantity=quantity, round_trip_commission=round_trip_commission,
    )

    update_balance(
        new_balance
    )

    create_position(
        symbol,
        quantity,
        price
    )

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO trades
        (
            symbol,
            trade_type,
            quantity,
            price,
            commission,
            gross_rr,
            net_rr
        )
        VALUES
        (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            symbol,
            "BUY",
            quantity,
            price,
            commission,
            gross_rr,
            net_rr
        )
    )

    conn.commit()
    conn.close()

    record_trade(
        "BUY",
        symbol,
        quantity,
        price
    )

    write_log(
        f"BUY {symbol} "
        f"{quantity} lot "
        f"{price} AZN | "
        f"Komissiya={commission:.4f} | "
        f"NetRR={net_rr:.2f}"
    )

    send_telegram_message(
        f"""
✅ BUY

Səhm: {symbol}
Miqdar: {quantity}
Qiymət: {price} AZN

Stop Loss: {stop_loss} AZN
Take Profit: {take_profit} AZN

Komissiya: {commission:.4f} AZN
Round-Trip Komissiya: {round_trip_commission:.4f} AZN

Gross R:R: {gross_rr:.2f}
Net R:R: {net_rr:.2f}

Yeni Balans:
{new_balance:.2f} AZN
"""
    )

    print(
        f"{symbol} alındı. Yeni balans: {new_balance}"
    )

    return True