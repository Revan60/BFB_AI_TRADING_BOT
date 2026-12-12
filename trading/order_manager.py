from config import COMMISSION_RATE, MIN_COMMISSION_FEE, MIN_NET_RR
from database.db import get_connection, log_system_event


# Keçmiş kodlarla uyğunluq üçün saxlanılır (tək ayaq, köhnə 0.1% dərəcə).
DEFAULT_COMMISSION_RATE = 0.001  # 0.1% BFB / broker komissiyası


def get_commission_params():
    """Komissiya parametrlərini qaytarır: settings cədvəli > config.py > default.

    Sxem miqrasiyası işləməmiş köhnə bazada belə mövcud funksionallıq sınmır:
    sorğu uğursuz olarsa config dəyərlərinə qayıdılır.
    """
    params = {
        "commission_rate": COMMISSION_RATE,
        "min_commission_fee": MIN_COMMISSION_FEE,
        "min_net_rr": MIN_NET_RR,
    }
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT commission_rate, min_commission_fee, min_net_rr FROM settings WHERE id = 1"
        )
        row = cursor.fetchone()
        conn.close()
        if row is not None:
            if row[0] is not None:
                params["commission_rate"] = row[0]
            if row[1] is not None:
                params["min_commission_fee"] = row[1]
            if row[2] is not None:
                params["min_net_rr"] = row[2]
    except Exception:
        pass
    return params


def calculate_commission(amount, rate=DEFAULT_COMMISSION_RATE):
    """Əməliyyat məbləğinə görə tək ayaq komissiyasını hesablayır (legacy uyğunluq)."""
    return round(amount * rate, 4)


def calculate_leg_commission(amount, rate=None, min_fee=None):
    """Tək komissiya ayağını hesablayır: max(amount * rate, min_fee)."""
    p = get_commission_params()
    r = COMMISSION_RATE if rate is None else rate
    f = MIN_COMMISSION_FEE if min_fee is None else min_fee
    # Bazada daha yeni parametr varsa onu istifadə et
    if rate is None and p["commission_rate"] is not None:
        r = p["commission_rate"]
    if min_fee is None and p["min_commission_fee"] is not None:
        f = p["min_commission_fee"]
    return round(max(amount * r, f), 4)


def calculate_round_trip_commission(entry_amount, exit_amount, rate=None, min_fee=None):
    """Round-trip (alış + satış) ümumi komissiyasını hesablayır.

    Hər ayaq minimum komissiya haqqına tabedir:
        round_trip = max(entry * rate, fee) + max(exit * rate, fee)
    """
    entry_leg = calculate_leg_commission(entry_amount, rate=rate, min_fee=min_fee)
    exit_leg = calculate_leg_commission(exit_amount, rate=rate, min_fee=min_fee)
    return round(entry_leg + exit_leg, 4)


def calculate_risk_reward(entry_price, stop_loss, take_profit):
    """Komissiyasız (gross) Risk/Gəlir nisbətini hesablayır."""
    if entry_price <= 0 or stop_loss <= 0 or take_profit <= 0:
        return 0.0
    risk = entry_price - stop_loss
    reward = take_profit - entry_price
    if risk <= 0 or reward <= 0:
        return 0.0
    return round(reward / risk, 4)


def calculate_net_rr(entry_price, stop_loss, take_profit, quantity=None,
                     round_trip_commission=None, rate=None, min_fee=None):
    """Komissiyadan sonra Net R:R-i hesablayır.

        Net R:R = (take_profit - entry - commission_per_share)
                / (entry - stop_loss + commission_per_share)

    commission_per_share = round_trip_commission / quantity
    (quantity verilməzsə, fərz edilir ki, round_trip_commission artıq
    vahid paya bölünüb / ya da birbaşa vahid pay komissiyası verilib).
    """
    if entry_price <= 0 or stop_loss <= 0 or take_profit <= 0:
        return 0.0
    risk = entry_price - stop_loss
    reward = take_profit - entry_price
    if risk <= 0 or reward <= 0:
        return 0.0

    if round_trip_commission is None:
        qty = quantity if quantity and quantity > 0 else 1
        entry_amount = entry_price * qty
        exit_amount = take_profit * qty
        round_trip_commission = calculate_round_trip_commission(
            entry_amount, exit_amount, rate=rate, min_fee=min_fee
        )
        commission_per_share = round_trip_commission / qty
    else:
        qty = quantity if quantity and quantity > 0 else 1
        commission_per_share = round_trip_commission / qty

    net_reward = reward - commission_per_share
    net_risk = risk + commission_per_share
    if net_reward <= 0 or net_risk <= 0:
        return 0.0
    return round(net_reward / net_risk, 4)


def check_net_rr(entry_price, stop_loss, take_profit, quantity=None,
                 round_trip_commission=None, min_net_rr=None, rate=None, min_fee=None):
    """Net R:R >= min_net_rr (default 2.0) şərtini yoxlayır. (keçdi, net_rr) qaytarır."""
    threshold = MIN_NET_RR if min_net_rr is None else min_net_rr
    if min_net_rr is None:
        threshold = get_commission_params()["min_net_rr"]
    net_rr = calculate_net_rr(
        entry_price, stop_loss, take_profit,
        quantity=quantity, round_trip_commission=round_trip_commission,
        rate=rate, min_fee=min_fee,
    )
    return net_rr >= threshold, net_rr


def calculate_position_rr_metrics(average_price, current_price, quantity):
    """Açıq mövqe üçün komissiya + R:R metrikləri (Dashboard / WebSocket payloadları üçün).

    Qaytarır:
        stop_loss, take_profit          — girişdən SL 5% / TP 20% (risk.take_profit/stop_loss)
        entry_commission                — alış ayağı komissiyası (AZN)
        exit_commission                 — cari qiymətlə satış ayağı komissiyası (AZN)
        round_trip_commission           — giriş + çıxış ayaqlarının cəmi (AZN)
        gross_rr                        — komissiyasız Risk/Gəlir nisbəti
        net_rr                          — round-trip komissiyadan sonra Net R:R
    """
    from risk.stop_loss import calculate_stop_loss
    from risk.take_profit import calculate_take_profit

    avg = average_price or 0
    curr = current_price or avg
    qty = quantity or 0

    if avg <= 0 or qty <= 0:
        return {
            "stop_loss": 0.0,
            "take_profit": 0.0,
            "entry_commission": 0.0,
            "exit_commission": 0.0,
            "round_trip_commission": 0.0,
            "gross_rr": 0.0,
            "net_rr": 0.0,
        }

    stop_loss = calculate_stop_loss(avg)
    take_profit = calculate_take_profit(avg)
    entry_commission = calculate_leg_commission(avg * qty)
    exit_commission = calculate_leg_commission(curr * qty)
    round_trip = round(entry_commission + exit_commission, 4)
    return {
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "entry_commission": entry_commission,
        "exit_commission": exit_commission,
        "round_trip_commission": round_trip,
        "gross_rr": calculate_risk_reward(avg, stop_loss, take_profit),
        "net_rr": calculate_net_rr(
            avg, stop_loss, take_profit,
            quantity=qty, round_trip_commission=round_trip,
        ),
    }


def create_order(symbol, order_type, quantity, price, reason="",
                 commission=0, gross_rr=0, net_rr=0):
    """Yeni sifarişi 'PENDING' statusu ilə orders cədvəlinə yazır və ID qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (symbol, order_type, quantity, price, status, reason,
                            commission, gross_rr, net_rr)
        VALUES (?, ?, ?, ?, 'PENDING', ?, ?, ?, ?)
    """, (symbol, order_type, quantity, price, reason, commission, gross_rr, net_rr))
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return order_id


def update_order_status(order_id, status, reason=None):
    """Sifarişin statusunu yeniləyir (FILLED, CANCELLED, FAILED)."""
    conn = get_connection()
    cursor = conn.cursor()
    if reason is not None:
        cursor.execute("""
            UPDATE orders
            SET status = ?, reason = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (status, reason, order_id))
    else:
        cursor.execute("""
            UPDATE orders
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (status, order_id))
    conn.commit()
    conn.close()
    log_system_event("INFO", "ORDER_MANAGER", f"Sifariş #{order_id} statusu: {status}")


def get_pending_orders():
    """Gözləyən sifarişlərin siyahısını qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, symbol, order_type, quantity, price, created_at,
               commission, gross_rr, net_rr
        FROM orders
        WHERE status = 'PENDING'
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows
