from database.db import get_connection, log_system_event


DEFAULT_COMMISSION_RATE = 0.001  # 0.1% BFB / broker komissiyası


def calculate_commission(amount, rate=DEFAULT_COMMISSION_RATE):
    """Əməliyyat məbləğinə görə komissiyanı hesablayır."""
    return round(amount * rate, 4)


def create_order(symbol, order_type, quantity, price, reason=""):
    """Yeni sifarişi 'PENDING' statusu ilə orders cədvəlinə yazır və ID qaytarır."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (symbol, order_type, quantity, price, status, reason)
        VALUES (?, ?, ?, ?, 'PENDING', ?)
    """, (symbol, order_type, quantity, price, reason))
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
        SELECT id, symbol, order_type, quantity, price, created_at
        FROM orders
        WHERE status = 'PENDING'
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows
